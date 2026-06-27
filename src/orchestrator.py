import os
import csv
import json
from litellm import completion
from rich.console import Console
from tools.scraper import Scraper
from memory.vector_db import VectorStorage

console = Console()

class AutonomousResearchOrchestrator:
    def __init__(self, depth_level: int, model_source: str, verbosity: str):
        self.depth_level = depth_level
        self.verbosity = verbosity
        
        # Configure model string for litellm
        if model_source.lower() == "ollama":
            self.model = "ollama/llama3"
        elif model_source.lower() == "openai":
            self.model = "gpt-4o"
        elif model_source.lower() == "anthropic":
            self.model = "claude-3-5-sonnet-20240620"
        elif model_source.lower() == "gemini":
            self.model = "gemini/gemini-pro"
        else:
            self.model = model_source
            
        self.workspace_dir = os.path.join(os.getcwd(), "workspace")
        self.temp_dir = os.path.join(os.getcwd(), "temp")
        os.makedirs(self.workspace_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)
        
        self.scraper = Scraper(use_playwright=True)
        self.memory = VectorStorage()

    def log_thought(self, action: str):
        if self.verbosity == "FULL":
            console.print(f"\n[bold magenta][THOUGHT][/bold magenta] {action}")
            
    def run(self, prompt: str, progress, task_id):
        self.log_thought(f"Decomposing prompt into tasks. Depth={self.depth_level}")
        
        # 1. Plan
        progress.update(task_id, description="[cyan]Phase 1: Planning Directed Acyclic Graph (DAG) of tasks...")
        tasks = self._plan_dag(prompt)
        
        # 2. Execute & 3. Verify & 4. Iterate
        progress.update(task_id, description="[cyan]Phase 2: Executing Toolset and Gathering Data...")
        gathered_data = []
        for t in tasks:
            self.log_thought(f"Executing task: {t.get('task')}")
            
            # Simple mock routing based on the task description
            if "scrape" in t.get("action", "").lower() or "search" in t.get("action", "").lower():
                url_to_scrape = t.get("url", "https://en.wikipedia.org/wiki/Special:Random")
                self.log_thought(f"Scraping URL: {url_to_scrape}")
                result = self.scraper.scrape(url_to_scrape)
                
                # Store in Vector DB if data is substantial
                if len(result) > 100:
                    self.log_thought(f"Storing scraped data into ChromaDB from {url_to_scrape}")
                    self.memory.store(content=result, source=url_to_scrape)
                
                gathered_data.append({"task": t.get("task"), "result": result[:500] + "... (truncated for quick view)"})
            else:
                gathered_data.append({"task": t.get("task"), "result": "Internal processing complete."})
            
        # Optional: Retrieve relevant context from Vector DB for synthesis
        self.log_thought("Retrieving aggregated context from Vector DB based on the prompt")
        rag_context = self.memory.retrieve(query=prompt, n_results=5)
        
        # 5. Output
        progress.update(task_id, description="[cyan]Phase 3: Synthesizing Final Report...")
        self.log_thought("Synthesizing information and generating structured outputs to /workspace")
        self._generate_outputs(prompt, gathered_data, rag_context)

        
    def _plan_dag(self, prompt: str) -> list:
        system_prompt = (
            "You are an Autonomous Research Orchestrator. Break down the user's research objective "
            "into a JSON list of granular tasks. Each task must have a 'task' description and an 'action' "
            "(e.g., 'scrape', 'analyze'). If the action is 'scrape', optionally include a 'url'. "
            "Output strictly valid JSON with the format: [{\"task\": \"...\", \"action\": \"...\", \"url\": \"...\"}]"
        )
        
        try:
            response = completion(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Research Objective: {prompt}\nDepth Level: {self.depth_level}"}
                ],
                response_format={ "type": "json_object" } # Using standard JSON if supported
            )
            
            content = response.choices[0].message.content
            # Basic parsing of JSON array
            start = content.find("[")
            end = content.rfind("]") + 1
            if start != -1 and end != -1:
                return json.loads(content[start:end])
            return [{"task": "Research analysis", "action": "analyze"}]
        except Exception as e:
            self.log_thought(f"Failed to generate DAG via LLM: {e}")
            return [
                {"task": f"Fallback search for {prompt}", "action": "scrape", "url": "https://wikipedia.org"}
            ]
        
    def _generate_outputs(self, prompt: str, data: list, rag_context: list):
        summary_path = os.path.join(self.workspace_dir, "research_summary.md")
        csv_path = os.path.join(self.workspace_dir, "raw_data.csv")
        
        try:
            # Optionally use LLM to summarize the data
            context_str = "\n".join(rag_context) if rag_context else "No deep context found."
            summary = completion(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a research summarizer. Summarize the findings based on the provided gathered data and deep RAG context."},
                    {"role": "user", "content": f"Objective: {prompt}\n\nGathered Task Data:\n{json.dumps(data)}\n\nDeep RAG Context:\n{context_str}"}
                ]
            ).choices[0].message.content
        except Exception as e:
            self.log_thought(f"LLM Synthesis failed: {e}")
            summary = f"Execution depth level {self.depth_level}. Data collected successfully but LLM synthesis failed."
        
        with open(summary_path, "w") as f:
            f.write(f"# Research Summary\n\n**Objective:** {prompt}\n\n## Findings\n\n{summary}\n")
            
        with open(csv_path, "w", newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Task", "Result"])
            for d in data:
                writer.writerow([d["task"], d["result"]])
