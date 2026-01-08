"""Image processing utilities for circular photo cropping."""

from __future__ import annotations

import base64
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


def create_circular_photo(
    photo_path: Path,
    size: int = 200,
    border_width: int = 3,
    border_color: str = "#E2E8F0",
) -> str:
    """Create a circular cropped photo with optional border.

    Args:
        photo_path: Path to the source image
        size: Output size (width and height) in pixels
        border_width: Width of the border in pixels
        border_color: Border color as hex string

    Returns:
        Base64-encoded PNG data URI string
    """
    # Open and convert to RGBA
    with Image.open(photo_path) as img:
        img = img.convert("RGBA")

        # Calculate the center crop region (square)
        width, height = img.size
        min_dim = min(width, height)
        left = (width - min_dim) // 2
        top = (height - min_dim) // 2
        right = left + min_dim
        bottom = top + min_dim

        # Crop to square
        img = img.crop((left, top, right, bottom))

        # Resize to target size (accounting for border)
        inner_size = size - (border_width * 2)
        img = img.resize((inner_size, inner_size), Image.Resampling.LANCZOS)

        # Create circular mask
        mask = Image.new("L", (inner_size, inner_size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, inner_size, inner_size), fill=255)

        # Apply mask
        output = Image.new("RGBA", (inner_size, inner_size), (0, 0, 0, 0))
        output.paste(img, (0, 0), mask=mask)

        # Create final image with border
        if border_width > 0:
            final = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            final_draw = ImageDraw.Draw(final)

            # Draw border circle
            border_color_rgb = _hex_to_rgb(border_color)
            final_draw.ellipse(
                (0, 0, size - 1, size - 1),
                fill=border_color_rgb + (255,),
            )

            # Paste circular photo on top
            paste_pos = (border_width, border_width)
            final.paste(output, paste_pos, mask=output)
            output = final

        # Convert to base64 data URI
        buffer = BytesIO()
        output.save(buffer, format="PNG", optimize=True)
        buffer.seek(0)
        b64_data = base64.b64encode(buffer.read()).decode("utf-8")

        return f"data:image/png;base64,{b64_data}"


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))  # type: ignore


def photo_exists(photo_path: str | Path | None) -> bool:
    """Check if photo path exists and is a valid image."""
    if photo_path is None:
        return False

    path = Path(photo_path)
    if not path.exists():
        return False

    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except Exception:
        return False
