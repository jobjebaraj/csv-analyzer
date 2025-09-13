"""Command-line interface for CSV analyzer."""

import logging
import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from .analyzer import CSVAnalyzer
from .models import AnalysisResult

console = Console()


def setup_logging(verbose: bool = False) -> None:
    """Set up logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()]
    )


def display_analysis_results(analysis: AnalysisResult) -> None:
    """Display analysis results in a formatted table."""
    
    # Main summary panel
    summary_text = f"""
📊 **File Analysis Summary**

📁 File: {analysis.file_path}
📋 Rows: {analysis.total_rows:,}
📋 Columns: {analysis.total_columns}
💾 Memory Usage: {analysis.memory_usage}
📈 Missing Data: {analysis.analysis_summary.get('missing_data_percentage', 0):.2f}%
    """
    
    console.print(Panel(summary_text, title="CSV Analysis Results", border_style="blue"))
    
    # Column details table
    table = Table(title="Column Details", show_header=True, header_style="bold magenta")
    table.add_column("Column Name", style="cyan", no_wrap=True)
    table.add_column("Data Type", style="green")
    table.add_column("Null Count", justify="right", style="red")
    table.add_column("Unique Values", justify="right", style="blue")
    table.add_column("Sample Values", style="yellow")
    
    for col in analysis.columns:
        sample_str = ", ".join(str(v) for v in col.sample_values[:3])
        if len(col.sample_values) > 3:
            sample_str += "..."
        
        table.add_row(
            col.name,
            col.data_type,
            str(col.null_count),
            str(col.unique_count),
            sample_str
        )
    
    console.print(table)


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose logging")
@click.pass_context
def main(ctx: click.Context, verbose: bool) -> None:
    """CSV Analyzer - A production-ready CSV data analysis tool."""
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    setup_logging(verbose)


@main.command()
@click.argument("file_path", type=click.Path(exists=True, path_type=Path))
@click.option("--encoding", "-e", default="utf-8", help="File encoding")
@click.option("--delimiter", "-d", default=",", help="CSV delimiter")
@click.option("--output", "-o", type=click.Path(path_type=Path), help="Output file for results")
@click.pass_context
def analyze(
    ctx: click.Context,
    file_path: Path,
    encoding: str,
    delimiter: str,
    output: Optional[Path]
) -> None:
    """Analyze a CSV file and display results."""
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Analyzing CSV file...", total=None)
            
            analyzer = CSVAnalyzer(encoding=encoding, delimiter=delimiter)
            results = analyzer.analyze(file_path)
            
            progress.update(task, description="Analysis complete!")
        
        display_analysis_results(results)
        
        if output:
            analyzer.export_analysis(output, results)
            console.print(f"✅ Results exported to: {output}", style="green")
            
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
        if ctx.obj.get("verbose"):
            console.print_exception()
        sys.exit(1)


@main.command()
@click.argument("file_path", type=click.Path(exists=True, path_type=Path))
@click.argument("column_name", type=str)
@click.option("--encoding", "-e", default="utf-8", help="File encoding")
@click.option("--delimiter", "-d", default=",", help="CSV delimiter")
@click.option("--limit", "-l", default=10, help="Number of values to display")
@click.pass_context
def column(
    ctx: click.Context,
    file_path: Path,
    column_name: str,
    encoding: str,
    delimiter: str,
    limit: int
) -> None:
    """Display data from a specific column."""
    
    try:
        analyzer = CSVAnalyzer(encoding=encoding, delimiter=delimiter)
        analyzer.load_csv(file_path)
        
        column_data = analyzer.get_column_data(column_name)
        
        console.print(f"\n📋 **Column: {column_name}**", style="bold blue")
        console.print(f"📊 Total values: {len(column_data)}")
        console.print(f"🔢 Unique values: {column_data.nunique()}")
        console.print(f"❌ Null values: {column_data.isnull().sum()}")
        
        console.print(f"\n📝 **First {limit} values:**")
        for i, value in enumerate(column_data.head(limit)):
            console.print(f"  {i+1:2d}. {value}")
            
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
        if ctx.obj.get("verbose"):
            console.print_exception()
        sys.exit(1)


@main.command()
@click.argument("file_path", type=click.Path(exists=True, path_type=Path))
@click.option("--encoding", "-e", default="utf-8", help="File encoding")
@click.option("--delimiter", "-d", default=",", help="CSV delimiter")
@click.pass_context
def info(
    ctx: click.Context,
    file_path: Path,
    encoding: str,
    delimiter: str
) -> None:
    """Display basic information about a CSV file."""
    
    try:
        analyzer = CSVAnalyzer(encoding=encoding, delimiter=delimiter)
        analyzer.load_csv(file_path)
        
        info_text = f"""
📁 **File:** {file_path}
📐 **Shape:** {analyzer.shape[0]:,} rows × {analyzer.shape[1]} columns
📋 **Columns:** {', '.join(analyzer.data.columns.tolist())}
💾 **Memory Usage:** {analyzer.data.memory_usage(deep=True).sum() / 1024**2:.2f} MB
        """
        
        console.print(Panel(info_text, title="File Information", border_style="green"))
        
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
        if ctx.obj.get("verbose"):
            console.print_exception()
        sys.exit(1)


if __name__ == "__main__":
    main()