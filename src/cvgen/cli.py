"""CVGen CLI - Command Line Interface for resume generation."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree

from .filters import filter_by_tags
from .loader import (
    ResumeLoadError,
    diff_resume_variant,
    load_resume,
    load_variant,
    merge_with_variant,
)
from .renderer import render_html, render_pdf, render_to_html_file

app = typer.Typer(
    name="cvgen",
    help="Generate professional resumes from YAML data files.",
    add_completion=False,
)
console = Console()


@app.command()
def build(
    input_file: Annotated[
        Path,
        typer.Option("--input", "-i", help="Path to resume YAML file"),
    ],
    output: Annotated[
        Path,
        typer.Option("--output", "-o", help="Output PDF path"),
    ] = Path("resume.pdf"),
    variant: Annotated[
        Optional[Path],
        typer.Option("--variant", "-v", help="Path to variant overlay YAML"),
    ] = None,
    theme: Annotated[
        str,
        typer.Option("--theme", "-t", help="Theme name (modern-blue, monochrome)"),
    ] = "modern-blue",
    photo: Annotated[
        Optional[Path],
        typer.Option("--photo", "-p", help="Path to headshot photo"),
    ] = None,
    include_tags: Annotated[
        Optional[str],
        typer.Option("--include-tags", help="Comma-separated tags to include"),
    ] = None,
    exclude_tags: Annotated[
        Optional[str],
        typer.Option("--exclude-tags", help="Comma-separated tags to exclude"),
    ] = None,
    html: Annotated[
        bool,
        typer.Option("--html", help="Also generate HTML output"),
    ] = False,
) -> None:
    """Build a PDF resume from YAML data."""
    try:
        # Load resume
        console.print(f"[blue]Loading resume from[/] {input_file}")
        resume = load_resume(input_file)

        # Apply variant if provided
        if variant:
            console.print(f"[blue]Applying variant:[/] {variant}")
            variant_overlay = load_variant(variant)
            resume = merge_with_variant(resume, variant_overlay)

        # Apply tag filters
        include_set = set(include_tags.split(",")) if include_tags else None
        exclude_set = set(exclude_tags.split(",")) if exclude_tags else None

        if include_set or exclude_set:
            console.print(f"[blue]Filtering by tags:[/] include={include_set}, exclude={exclude_set}")
            resume = filter_by_tags(resume, include_set, exclude_set)

        # Render HTML
        console.print(f"[blue]Rendering with theme:[/] {theme}")
        html_content = render_html(
            resume,
            theme=theme,
            photo_path=photo,
            base_path=input_file.parent,
        )

        # Save HTML if requested
        if html:
            html_output = output.with_suffix(".html")
            render_to_html_file(html_content, html_output)
            console.print(f"[green]✓[/] HTML saved to {html_output}")

        # Render PDF
        output.parent.mkdir(parents=True, exist_ok=True)
        render_pdf(html_content, output)
        console.print(f"[green]✓[/] PDF saved to {output}")

    except ResumeLoadError as e:
        console.print(f"[red]Error:[/] {e.message}")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Unexpected error:[/] {e}")
        raise typer.Exit(1)


@app.command()
def validate(
    input_file: Annotated[
        Path,
        typer.Argument(help="Path to resume YAML file to validate"),
    ],
) -> None:
    """Validate a resume YAML file."""
    try:
        console.print(f"[blue]Validating[/] {input_file}...")
        resume = load_resume(input_file)

        # Show summary
        console.print(Panel.fit(
            f"[green]✓ Valid resume file[/]\n\n"
            f"[bold]Name:[/] {resume.contact.name}\n"
            f"[bold]Title:[/] {resume.contact.title}\n"
            f"[bold]Experience entries:[/] {len(resume.experience)}\n"
            f"[bold]Education entries:[/] {len(resume.education)}\n"
            f"[bold]Skill groups:[/] {len(resume.skills)}\n"
            f"[bold]Certificates:[/] {len(resume.certificates)}",
            title="Validation Result",
            border_style="green",
        ))

    except ResumeLoadError as e:
        console.print(Panel.fit(
            f"[red]✗ Validation failed[/]\n\n{e.message}",
            title="Validation Error",
            border_style="red",
        ))
        raise typer.Exit(1)


@app.command()
def diff(
    base_file: Annotated[
        Path,
        typer.Argument(help="Base resume YAML file"),
    ],
    variant_file: Annotated[
        Path,
        typer.Argument(help="Variant overlay YAML file"),
    ],
) -> None:
    """Show differences between base resume and variant overlay."""
    try:
        console.print(f"[blue]Comparing[/] {base_file.name} [blue]with[/] {variant_file.name}\n")

        base = load_resume(base_file)
        variant = load_variant(variant_file)

        diff_result = diff_resume_variant(base, variant)

        # Display diff
        console.print(Panel.fit(
            f"[bold]Variant:[/] {diff_result['name']}",
            border_style="blue",
        ))

        if not diff_result["changes"]:
            console.print("[yellow]No changes detected in variant.[/]")
            return

        table = Table(title="Changes", show_header=True, header_style="bold blue")
        table.add_column("Field", style="cyan")
        table.add_column("Action", style="green")
        table.add_column("Details", style="white")

        for change in diff_result["changes"]:
            field = change["field"]
            action = change["action"]

            # Format details based on change type
            if "new_value" in change:
                details = str(change["new_value"])[:60]
            elif "affected_ids" in change:
                details = f"IDs: {', '.join(change['affected_ids'])}"
            elif "categories" in change:
                details = f"Categories: {', '.join(change['categories'])}"
            elif "fields" in change:
                details = f"Fields: {', '.join(change['fields'])}"
            elif "languages" in change:
                details = f"Languages: {', '.join(change['languages'])}"
            else:
                details = "—"

            table.add_row(field, action, details)

        console.print(table)

    except ResumeLoadError as e:
        console.print(f"[red]Error:[/] {e.message}")
        raise typer.Exit(1)


@app.command()
def init(
    directory: Annotated[
        Path,
        typer.Argument(help="Directory to initialize"),
    ] = Path("."),
    force: Annotated[
        bool,
        typer.Option("--force", "-f", help="Overwrite existing files"),
    ] = False,
) -> None:
    """Initialize a new resume project with starter files."""
    from .starter import create_starter_files

    try:
        created_files = create_starter_files(directory, force=force)

        tree = Tree(f"[bold blue]{directory}[/]")
        for file_path in created_files:
            rel_path = file_path.relative_to(directory)
            tree.add(f"[green]✓[/] {rel_path}")

        console.print(Panel.fit(
            tree,
            title="Created Files",
            border_style="green",
        ))

        console.print("\n[bold]Next steps:[/]")
        console.print("  1. Edit [cyan]resume.yaml[/] with your information")
        console.print("  2. Add your photo as [cyan]assets/photo.jpg[/]")
        console.print("  3. Run [cyan]cvgen build --input resume.yaml --output resume.pdf[/]")

    except FileExistsError as e:
        console.print(f"[red]Error:[/] {e}")
        console.print("Use [cyan]--force[/] to overwrite existing files.")
        raise typer.Exit(1)


@app.command()
def themes() -> None:
    """List available themes."""
    table = Table(title="Available Themes", show_header=True, header_style="bold blue")
    table.add_column("Theme", style="cyan")
    table.add_column("Description", style="white")

    table.add_row("modern-blue", "Professional blue accent, clean and modern")
    table.add_row("monochrome", "Elegant black and white, grayscale photo")

    console.print(table)


if __name__ == "__main__":
    app()
