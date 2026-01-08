"""HTML/PDF rendering using Jinja2 and WeasyPrint."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration

from .models import Resume
from .image_utils import create_circular_photo, photo_exists


# Get package directories
PACKAGE_DIR = Path(__file__).parent
ROOT_DIR = PACKAGE_DIR.parent.parent
TEMPLATES_DIR = ROOT_DIR / "templates"
ASSETS_DIR = ROOT_DIR / "assets"
STYLES_DIR = TEMPLATES_DIR / "styles"


def get_jinja_env() -> Environment:
    """Create Jinja2 environment with template loader."""
    return Environment(
        loader=FileSystemLoader(TEMPLATES_DIR),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def render_html(
    resume: Resume,
    theme: Literal["modern-blue", "monochrome"] = "modern-blue",
    photo_path: Path | None = None,
    base_path: Path | None = None,
) -> str:
    """Render resume to HTML string.

    Args:
        resume: The resume data to render
        theme: Theme name (modern-blue or monochrome)
        photo_path: Optional path to headshot photo
        base_path: Base path for resolving relative paths (e.g., photo)

    Returns:
        Rendered HTML string
    """
    env = get_jinja_env()
    template = env.get_template("base.html.j2")

    # Process photo
    photo_data_uri = None
    if photo_path and photo_exists(photo_path):
        photo_data_uri = create_circular_photo(photo_path)
    elif resume.contact.photo and base_path:
        full_photo_path = base_path / resume.contact.photo
        if photo_exists(full_photo_path):
            photo_data_uri = create_circular_photo(full_photo_path)

    # Load CSS
    css_file = STYLES_DIR / f"{theme}.css"
    if not css_file.exists():
        css_file = STYLES_DIR / "modern-blue.css"

    css_content = css_file.read_text(encoding="utf-8")

    # Load icons
    icons = _load_icons()

    # Render template
    html = template.render(
        resume=resume,
        photo=photo_data_uri,
        css=css_content,
        icons=icons,
        theme=theme,
    )

    return html


def render_pdf(
    html: str,
    output_path: Path,
) -> None:
    """Render HTML to PDF using WeasyPrint.

    Args:
        html: The HTML string to render
        output_path: Path to write the PDF file
    """
    font_config = FontConfiguration()

    # Create HTML document
    html_doc = HTML(string=html, base_url=str(ASSETS_DIR))

    # Render to PDF
    html_doc.write_pdf(
        output_path,
        font_config=font_config,
    )


def render_to_html_file(
    html: str,
    output_path: Path,
) -> None:
    """Save HTML to a file for preview.

    Args:
        html: The HTML string to save
        output_path: Path to write the HTML file
    """
    output_path.write_text(html, encoding="utf-8")


def _load_icons() -> dict[str, str]:
    """Load SVG icons as inline strings."""
    icons_dir = ASSETS_DIR / "icons"

    icons = {
        "email": """<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>""",
        "phone": """<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>""",
        "location": """<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>""",
        "linkedin": """<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/></svg>""",
        "github": """<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/></svg>""",
        "website": """<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg>""",
    }

    # Try to load from files if they exist
    for icon_name in icons:
        icon_file = icons_dir / f"{icon_name}.svg"
        if icon_file.exists():
            icons[icon_name] = icon_file.read_text(encoding="utf-8")

    return icons
