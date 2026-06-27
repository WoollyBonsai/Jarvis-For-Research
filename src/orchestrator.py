import os
import csv
from litellm import completion
from rich.console import Console

console = Console()

class AutonomousResearchOrchestrator:
    def __init__(self, depth_level: int, model_source: str, verbosity: str):
        self.depth_level = depth_level
        self.verbosity = verbosity
        
        # Configure model string for litellm
        if model_source.lower() == "ollama":
            self.model = "ollama/llama3" # Defaulting to llama3, can be parameterized
        elif model_source.lower() == "openai":
            self.model = "gpt-4o"
        elif model_source.lower() == "anthropic":
            self.model = "claude-3-5-sonnet-20240620"
        elif model_source.lower() == "gemini":
            self.model = "gemini/gemini-pro"
        else:
            self.model = model_source # Fallback to user provided string
            
        self.workspace_dir = os.path.join(os.getcwd(), "workspace")
        self.temp_dir = os.path.join(os.getcwd(), "temp")
        os.makedirs(self.workspace_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)

    def log_thought(self, action: str):
        if self.verbosity == "FULL":
            console.print(f"\n[bold magenta][THOUGHT][/bold magenta] {action}")
            
    def run(self, prompt: str, progress, task_id):
        self.log_thought(f"Decomposing prompt into tasks. Depth={self.depth_level}")
        
        # 1. Plan
        progress.update(task_id, description="[cyan]Phase 1: Planning and Decomposition...")
        tasks = self._plan_dag(prompt)
        
        # 2. Execute & 3. Verify & 4. Iterate (Mocked Loop)
        progress.update(task_id, description="[cyan]Phase 2: Executing Toolset and Scraping...")
        gathered_data = []
        for t in tasks:
            self.log_thought(f"Executing task: {t}")
            # Here we would call Playwright/Firecrawl etc.
            gathered_data.append({"task": t, "result": "Data gathered."})
            
        # 5. Output
        progress.update(task_id, description="[cyan]Phase 3: Synthesizing Final Report...")
        self.log_thought("Saving structured outputs to /workspace")
        self._generate_outputs(prompt, gathered_data)
        
    def _plan_dag(self, prompt: str) -> list:
        # In a real scenario, we'd use litellm to parse the prompt into tasks.
        return [
            f"Search web for {prompt}",
            "Scrape primary sources",
            "Cross-reference facts"
        ]
        
    def _generate_outputs(self, prompt: str, data: list):
        summary_path = os.path.join(self.workspace_dir, "research_summary.md")
        csv_path = os.path.join(self.workspace_dir, "raw_data.csv")
        
        with open(summary_path, "w") as f:
            f.write(f"# Research Summary\n\n**Objective:** {prompt}\n\n## Findings\n")
            f.write(f"Executed with depth level {self.depth_level}.\n")
            
        with open(csv_path, "w", newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Task", "Result"])
            for d in data:
                writer.writerow([d["task"], d["result"]])
