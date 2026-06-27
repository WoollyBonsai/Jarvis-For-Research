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

@app.command()
def interactive():
    """
    Launch the ARO Interactive CLI (Gemini-style loop).
    """
    from rich.prompt import Prompt
    from rich.panel import Panel
    
    load_dotenv()
    console.print(Panel.fit("[bold magenta]ARO Interactive Terminal[/bold magenta]\nType [yellow]/help[/yellow] for commands or just enter your research prompt.", border_style="cyan"))
    
    # State
    current_depth = 1
    current_model = "ollama"
    current_verbosity = "MINIMAL"
    
    while True:
        try:
            user_input = Prompt.ask("\n[bold green]ARO>[/bold green]").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ["/exit", "/quit"]:
                console.print("[bold red]Shutting down ARO...[/bold red]")
                break
            elif user_input.lower() == "/help":
                console.print("[cyan]Commands:[/cyan]")
                console.print("  [yellow]/set depth <1-3>[/yellow]     - Set execution depth")
                console.print("  [yellow]/set model <name>[/yellow]    - Set model source (ollama, openai, gemini, etc)")
                console.print("  [yellow]/set verbosity <v>[/yellow]  - Set verbosity (MINIMAL or FULL)")
                console.print("  [yellow]/status[/yellow]            - Show current settings")
                console.print("  [yellow]/clear temp[/yellow]        - Clear /temp directory")
                console.print("  [yellow]<any other text>[/yellow]   - Start research task")
            elif user_input.lower() == "/status":
                console.print(f"[bold blue]Depth:[/bold blue] {current_depth} | [bold blue]Model:[/bold blue] {current_model} | [bold blue]Verbosity:[/bold blue] {current_verbosity}")
            elif user_input.lower() == "/clear temp":
                temp_dir = os.path.join(os.getcwd(), "temp")
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir)
                    os.makedirs(temp_dir)
                    console.print("[bold yellow]Cleared /temp directory.[/bold yellow]")
            elif user_input.lower().startswith("/set "):
                parts = user_input.split(" ")
                if len(parts) >= 3:
                    key = parts[1].lower()
                    val = parts[2].lower()
                    if key == "depth" and val in ["1", "2", "3"]:
                        current_depth = int(val)
                        console.print(f"[green]Depth set to {current_depth}[/green]")
                    elif key == "model":
                        current_model = val
                        console.print(f"[green]Model set to {current_model}[/green]")
                    elif key == "verbosity" and val.upper() in ["FULL", "MINIMAL"]:
                        current_verbosity = val.upper()
                        console.print(f"[green]Verbosity set to {current_verbosity}[/green]")
                    else:
                        console.print("[red]Invalid set command.[/red]")
            else:
                # Treat as a research prompt
                console.print(f"[bold cyan]Starting Research:[/bold cyan] {user_input}")
                orchestrator = AutonomousResearchOrchestrator(
                    depth_level=current_depth,
                    model_source=current_model,
                    verbosity=current_verbosity
                )
                
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    transient=False,
                ) as progress:
                    task = progress.add_task("[green]Planning DAG...", total=None)
                    orchestrator.run(user_input, progress, task)
                console.print("[bold green]Research complete![/bold green]")
                
        except KeyboardInterrupt:
            console.print("\n[bold red]Interrupted. Type /exit to quit.[/bold red]")
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    app()
