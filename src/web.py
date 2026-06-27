import os
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

# Ensure orchestrator can be imported
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from orchestrator import AutonomousResearchOrchestrator

load_dotenv()

app = FastAPI(title="ARO Web Interface")

# Serve static files for the UI
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")

class ResearchRequest(BaseModel):
    prompt: str
    depth: int = 1
    model: str = "ollama"
    verbosity: str = "MINIMAL"

# A dummy progress mock for the orchestrator when running in web mode
class DummyProgress:
    def update(self, task_id, description=None, **kwargs):
        pass
    def add_task(self, description, **kwargs):
        return 1

@app.get("/")
def read_root():
    return FileResponse(os.path.join(os.path.dirname(__file__), "static", "index.html"))

@app.post("/api/research")
def do_research(req: ResearchRequest):
    orchestrator = AutonomousResearchOrchestrator(
        depth_level=req.depth,
        model_source=req.model,
        verbosity=req.verbosity
    )
    
    progress = DummyProgress()
    
    try:
        orchestrator.run(req.prompt, progress, 1)
        
        # Read the summary back to send to UI
        summary_path = os.path.join(os.getcwd(), "workspace", "research_summary.md")
        if os.path.exists(summary_path):
            with open(summary_path, "r") as f:
                content = f.read()
            return {"status": "success", "markdown": content}
        return {"status": "success", "markdown": "Research complete. No summary generated."}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})
