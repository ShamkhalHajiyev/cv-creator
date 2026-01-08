# CVGen - Professional Resume Generator

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A production-ready Python CLI tool that generates high-end, modern 2-column professional resumes from YAML data files.

## Features

- 📝 **YAML-based resume data** - Easy to edit, version control friendly
- 🎨 **Modern 2-column design** - Professional layout with sidebar and main content
- 🔀 **Variant overlays** - Tailor your resume for different positions without duplication
- 🏷️ **Tag-based filtering** - Include/exclude content based on tags
- ✅ **Validation** - Friendly error messages with Pydantic
- 📄 **PDF/HTML output** - ATS-compatible with selectable text
- 🎯 **Multiple themes** - Modern blue and monochrome options

## Quick Start

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager

### Installation

```bash
# Clone the repository
git clone https://github.com/ShamkhalHajiyev/cv-creator.git
cd cv-creator

# Install dependencies with uv
uv sync

# Verify installation
uv run cvgen --help
```

### OS-Specific Dependencies

CVGen uses WeasyPrint for PDF generation, which requires some system libraries:

#### macOS
```bash
brew install cairo pango gdk-pixbuf libffi
```

#### Ubuntu/Debian
```bash
sudo apt-get install libcairo2 libpango-1.0-0 libgdk-pixbuf2.0-0 libffi-dev
```

#### Windows
Download and install the GTK3 runtime from the [WeasyPrint documentation](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows).

### Generate Your First Resume

```bash
# Initialize starter files
uv run cvgen init my-resume

# Edit resume.yaml with your information
# Add your photo as my-resume/assets/photo.jpg

# Generate PDF
uv run cvgen build --input my-resume/resume.yaml --output resume.pdf
```

## Usage

### CLI Commands

#### Build Resume
```bash
# Basic build
uv run cvgen build --input resume.yaml --output resume.pdf

# Build with theme
uv run cvgen build --input resume.yaml --output resume.pdf --theme modern-blue

# Build with variant overlay
uv run cvgen build --input resume.yaml --variant variants/ml_engineer.yaml --output resume_ml.pdf

# Build with tag filtering
uv run cvgen build --input resume.yaml --include-tags ml,cloud --exclude-tags academia --output resume.pdf

# Generate HTML alongside PDF
uv run cvgen build --input resume.yaml --output resume.pdf --html

# Specify photo
uv run cvgen build --input resume.yaml --output resume.pdf --photo assets/photo.jpg
```

#### Validate Resume
```bash
uv run cvgen validate resume.yaml
```

#### Compare Base vs Variant
```bash
uv run cvgen diff resume.yaml variants/ml_engineer.yaml
```

#### Initialize New Resume
```bash
uv run cvgen init                    # Current directory
uv run cvgen init my-resume          # Specific directory
uv run cvgen init my-resume --force  # Overwrite existing files
```

#### List Themes
```bash
uv run cvgen themes
```

## Resume YAML Format

### Basic Structure

```yaml
contact:
  name: "Your Name"
  title: "Your Title"
  email: "your.email@example.com"
  phone: "+1-555-123-4567"
  location: "City, Country"
  linkedin: "linkedin.com/in/yourprofile"
  github: "github.com/yourusername"
  photo: "assets/photo.jpg"

summary: |
  Your professional summary goes here.
  It can span multiple lines.

summary_in_sidebar: false  # true = show in sidebar, false = main column

skills:
  - category: "Programming"
    priority: 1
    skills:
      - name: "Python"
        level: 5
        tags: [core, ml]
        enabled: true

experience:
  - id: "company-role"
    company: "Company Name"
    location: "City, State"
    title: "Your Title"
    start_date: "01/2023"
    end_date: "Present"
    tags: [ml, leadership]
    enabled: true
    priority: 1
    bullets:
      - text: "Achievement or responsibility"
        tags: [ml]
        enabled: true

education:
  - id: "university-degree"
    institution: "University Name"
    degree: "Master of Science"
    field: "Computer Science"
    start_date: "09/2019"
    end_date: "06/2021"
    enabled: true

certificates:
  - id: "cert-id"
    name: "Certification Name"
    issuer: "Issuing Organization"
    date: "2023"
    enabled: true

languages:
  - name: "English"
    level: "Native"
    enabled: true

hobbies:
  - "Hobby 1"
  - "Hobby 2"
```

### Adding a New Job

Copy an existing experience block and modify:

```yaml
experience:
  # Existing job
  - id: "current-job"
    company: "Current Company"
    # ...

  # New job - just copy and paste, then modify
  - id: "new-job"
    company: "New Company"
    location: "New Location"
    title: "New Title"
    start_date: "01/2024"
    end_date: "Present"
    tags: [relevant-tags]
    enabled: true
    priority: 1
    bullets:
      - text: "Your first achievement"
        enabled: true
      - text: "Your second achievement"
        enabled: true
```

### Using Tags

Tags allow you to filter content for different job applications:

```yaml
# In your resume.yaml
bullets:
  - text: "Built ML models for production"
    tags: [ml, production]
  - text: "Led data science team"
    tags: [leadership, management]
  - text: "Published academic papers"
    tags: [academia, research]
```

Then filter when building:
```bash
# Include only ML and production content
uv run cvgen build --input resume.yaml --include-tags ml,production --output resume_ml.pdf

# Exclude academic content
uv run cvgen build --input resume.yaml --exclude-tags academia --output resume_industry.pdf
```

### Using Variants

Variants allow you to tailor your resume without duplicating the entire file:

```yaml
# variants/ml_engineer.yaml
name: "ML Engineer"
description: "Tailored for ML Engineer positions"

# Override just the summary
summary: |
  Machine Learning Engineer with expertise in...

# Override job titles
experience_overrides:
  current-job:
    title: "Machine Learning Engineer"

# Replace skills with ML-focused ones
merge_strategy:
  skills: replace

skills:
  - category: "Machine Learning"
    skills:
      - name: "PyTorch"
        level: 5
      - name: "TensorFlow"
        level: 4
```

Build with variant:
```bash
uv run cvgen build --input resume.yaml --variant variants/ml_engineer.yaml --output resume_ml.pdf
```

### Merge Strategies

When using variants, control how lists are merged:

| Strategy | Behavior |
|----------|----------|
| `replace` | Completely replace the base list |
| `append` | Add overlay items to the end of base list |
| `by_id` | Match items by ID, merge matching items, add new ones |

```yaml
merge_strategy:
  experience: by_id    # Merge matching jobs, add new ones
  education: by_id     # Same for education
  skills: replace      # Completely replace skills list
  projects: append     # Add projects to existing list
  certificates: by_id  # Merge matching certs
```

## Themes

### Modern Blue (default)
Professional blue accent, clean and modern design.
```bash
uv run cvgen build --input resume.yaml --theme modern-blue
```

### Monochrome
Elegant black and white with grayscale photo.
```bash
uv run cvgen build --input resume.yaml --theme monochrome
```

## Project Structure

```
cv-creator/
├── src/cvgen/
│   ├── __init__.py
│   ├── cli.py           # CLI commands
│   ├── models.py        # Pydantic schemas
│   ├── loader.py        # YAML loading & merging
│   ├── renderer.py      # HTML/PDF generation
│   ├── filters.py       # Tag filtering
│   ├── image_utils.py   # Photo processing
│   └── starter.py       # Starter file templates
├── templates/
│   ├── base.html.j2     # Main HTML template
│   └── styles/
│       ├── modern-blue.css
│       └── monochrome.css
├── examples/
│   ├── resume.yaml
│   └── variants/
│       ├── ml_engineer.yaml
│       └── analytics_lead.yaml
├── tests/
├── assets/
├── pyproject.toml
└── README.md
```

## Development

### Running Tests

```bash
uv run pytest tests/ -v
```

### Running with Coverage

```bash
uv run pytest tests/ -v --cov=cvgen --cov-report=html
```

## Troubleshooting

### WeasyPrint Installation Issues

If you get errors about missing libraries, ensure you've installed the system dependencies:

```bash
# macOS
brew install cairo pango gdk-pixbuf libffi

# Ubuntu/Debian  
sudo apt-get install libcairo2 libpango-1.0-0 libgdk-pixbuf2.0-0 libffi-dev
```

### Font Issues

The templates use the Inter font family. If fonts look wrong:

1. Install Inter from [Google Fonts](https://fonts.google.com/specimen/Inter)
2. Or use system sans-serif by modifying the CSS `--font-family` variable

### PDF Not Generating

1. Check that WeasyPrint dependencies are installed
2. Validate your YAML file: `uv run cvgen validate resume.yaml`
3. Try generating HTML first: `uv run cvgen build --input resume.yaml --output test.pdf --html`
4. Open the HTML file to check for rendering issues

### Photo Not Showing

1. Ensure the photo path in YAML is relative to the YAML file location
2. Supported formats: JPG, PNG
3. Photo will be cropped to a circle automatically

## License

MIT License - see [LICENSE](LICENSE) for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
