"""
Rich-based TUI module for Dart Documentation Builder.
Provides beautiful console output, styled banners, step logs, and live progress bars.
"""

from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
)
from rich.text import Text

console = Console()


def is_tty() -> bool:
    return console.is_terminal


def print_banner(title: str = "Dart Documentation Builder"):
    """Print fancy banner using Rich Panel."""
    panel = Panel(
        Text(f"🎯 {title}", style="bold magenta", justify="center"),
        border_style="cyan",
        expand=False,
        padding=(0, 4),
    )
    console.print()
    console.print(panel)
    console.print()


def print_step(icon: str, message: str, detail: str = ""):
    detail_str = f" ([dim]{detail}[/dim])" if detail else ""
    console.print(f" [bold cyan]{icon}[/bold cyan]  [bold]{message}[/bold]{detail_str}")


def print_success(message: str):
    console.print(f" [bold green]✨[/bold green]  [bold green]{message}[/bold green]")


def print_error(message: str):
    console.print(f" [bold red]❌[/bold red]  [bold red]{message}[/bold red]")


class Spinner:
    """Rich spinner context manager for single tasks."""

    def __init__(self, message: str = "Processing..."):
        self.message = message
        self.status = console.status(f"[cyan]{message}[/cyan]", spinner="dots")

    def __enter__(self):
        self.status.start()
        return self

    def __exit__(self, exc_type=None, exc_val=None, exc_tb=None):
        self.status.stop()


class MultiSpinner:
    """Rich live progress tracking for multi-task operations."""

    def __init__(self, tasks: list[str]):
        self.progress = Progress(
            SpinnerColumn(spinner_name="dots", style="bold magenta"),
            TextColumn("[bold cyan]{task.description}[/bold cyan]"),
            BarColumn(),
            TaskProgressColumn(),
            console=console,
            transient=False,
        )
        self.task_ids = {}
        for t in tasks:
            self.task_ids[t] = self.progress.add_task(t, total=100)

    def update(
        self, task: str, status: str, finished: bool = False, success: bool = True
    ):
        task_id = self.task_ids.get(task)
        if task_id is not None:
            if finished:
                icon = "✨" if success else "❌"
                desc = (
                    f"[bold green]{icon} {task} → {status}[/bold green]"
                    if success
                    else f"[bold red]{icon} {task} → {status}[/bold red]"
                )
                self.progress.update(task_id, completed=100, description=desc)
            else:
                self.progress.update(task_id, description=f"{task}: {status}")

    def __enter__(self):
        self.progress.start()
        return self

    def __exit__(self, exc_type=None, exc_val=None, exc_tb=None):
        self.progress.stop()
