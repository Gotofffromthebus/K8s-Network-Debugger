#!/usr/bin/env python3
"""
K8s Network Debugger - Main Entry Point

AI-Powered Kubernetes Network Diagnostics Tool
"""

import asyncio
import sys
from pathlib import Path

import typer
import uvicorn
from rich.console import Console
from rich.panel import Panel

from backend.app import create_app
from backend.config import settings
from backend.cli import cli_app

# Initialize console for rich output
console = Console()

app = typer.Typer(
    name="knd",
    help="🧠 K8s Network Debugger - AI-Powered Network Diagnostics",
    add_completion=False,
)

@app.command()
def analyze(
    namespace: str = typer.Option("default", "--namespace", "-n", help="Kubernetes namespace to analyze"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output"),
    output: str = typer.Option("table", "--output", "-o", help="Output format: table, json, yaml"),
):
    """🔍 Analyze network connectivity in a Kubernetes namespace"""
    console.print(f"[bold blue]🔍 Analyzing network in namespace: {namespace}[/bold blue]")
    
    # TODO: Implement network analysis logic
    console.print("[yellow]⚠️  Analysis feature coming soon![/yellow]")
    console.print(f"Namespace: {namespace}")
    console.print(f"Verbose: {verbose}")
    console.print(f"Output format: {output}")

@app.command()
def visualize(
    namespace: str = typer.Option("default", "--namespace", "-n", help="Kubernetes namespace to visualize"),
    interactive: bool = typer.Option(True, "--interactive", "-i", help="Open interactive web interface"),
):
    """📊 Visualize network topology"""
    console.print(f"[bold green]📊 Visualizing network topology for: {namespace}[/bold green]")
    
    if interactive:
        console.print("[blue]🌐 Starting web interface...[/blue]")
        # TODO: Start web server
        console.print("[yellow]⚠️  Web interface coming soon![/yellow]")
    else:
        console.print("[yellow]⚠️  CLI visualization coming soon![/yellow]")

@app.command()
def ai_analyze(
    namespace: str = typer.Option("default", "--namespace", "-n", help="Kubernetes namespace to analyze"),
    question: str = typer.Option("", "--question", "-q", help="Specific question for AI analysis"),
):
    """🤖 AI-powered network analysis and recommendations"""
    console.print(f"[bold magenta]🤖 AI Analysis for namespace: {namespace}[/bold magenta]")
    
    if question:
        console.print(f"[blue]Question: {question}[/blue]")
    
    # TODO: Implement AI analysis
    console.print("[yellow]⚠️  AI analysis coming soon![/yellow]")

@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", "--host", help="Host to bind to"),
    port: int = typer.Option(8080, "--port", help="Port to bind to"),
    reload: bool = typer.Option(False, "--reload", help="Enable auto-reload for development"),
):
    """🚀 Start the KND web server"""
    console.print(Panel.fit(
        f"[bold green]🚀 Starting K8s Network Debugger Server[/bold green]\n"
        f"Host: {host}\n"
        f"Port: {port}\n"
        f"Reload: {reload}",
        title="KND Server",
        border_style="green"
    ))
    
    uvicorn.run(
        "backend.app:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )

@app.command()
def version():
    """📋 Show version information"""
    console.print(Panel.fit(
        "[bold blue]K8s Network Debugger (KND)[/bold blue]\n"
        "Version: 1.0.0\n"
        "AI-Powered Network Diagnostics\n"
        "Built with ❤️ for Kubernetes",
        title="Version Info",
        border_style="blue"
    ))

def main():
    """Main entry point"""
    try:
        app()
    except KeyboardInterrupt:
        console.print("\n[yellow]👋 Goodbye![/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")
        sys.exit(1)

if __name__ == "__main__":
    main()
