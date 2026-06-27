import typer
import os
import shutil
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from dotenv import load_dotenv

from orchestrator import AutonomousResearchOrchestrator

app = typer.Typer(help="Autonomous Research Orchestrator (ARO) CLI")
console = Console()

@app.command()
def research(
    prompt: str = typer.Argument(..., help="Primary research objective/prompt"),
    depth_level: int = typer.Option(1, "--depth", "-d", help="Execution depth level (1-3)", min=1, max=3),
    model_source: str = typer.Option("gemini", "--model", "-m", help="Model source (e.g., openai, anthropic, gemini, ollama)"),
    verbosity: str = typer.Option("MINIMAL", "--verbosity", "-v", help="Verbosity (FULL | MINIMAL)"),
    clear_temp: bool = typer.Option(False, "--clear-temp", help="Manually clear the /temp directory before starting")
):
    """
    Start a new research objective.
    """
    load_dotenv()
    
    if clear_temp:
        temp_dir = os.path.join(os.getcwd(), "temp")
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            os.makedirs(temp_dir)
            console.print("[bold yellow]Cleared /temp directory.[/bold yellow]")

    console.print(f"[bold cyan]Starting Research Objective:[/bold cyan] {prompt}")
    console.print(f"[bold blue]Depth Level:[/bold blue] {depth_level} | [bold blue]Model:[/bold blue] {model_source} | [bold blue]Verbosity:[/bold blue] {verbosity}")
    
    orchestrator = AutonomousResearchOrchestrator(
        depth_level=depth_level,
        model_source=model_source,
        verbosity=verbosity
    )
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=False,
    ) as progress:
        task = progress.add_task("[green]Planning Directed Acyclic Graph (DAG) of tasks...", total=None)
        
        # Execute the loop
        orchestrator.run(prompt, progress, task)
        
    console.print("[bold green]Research complete! Check /workspace for outputs.[/bold green]")

if __name__ == "__main__":
    app()
