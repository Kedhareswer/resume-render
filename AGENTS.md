# AGENTS.md

Guidelines for agentic coding assistants working in this repository.

## Project Overview

This is a Python-based programmatic resume renderer that generates styled PDF resumes from JSON data using ReportLab.

## Build/Lint/Test Commands

### Setup
```bash
python -m pip install -r requirements.txt
```

### Generate Assets
```bash
python generate_demo_assets.py
```

### Build (Generate Resume PDF)
```bash
python render_resume.py --data resume_data.json --output output/resume.pdf
```

### Verify Output
```bash
python verify_resume.py --pdf output/resume.pdf
```

### Run All Steps
```bash
python -m pip install -r requirements.txt && python generate_demo_assets.py && python render_resume.py && python verify_resume.py
```

### Testing

This project uses a verification script (`verify_resume.py`) rather than a traditional test framework. To test changes:

```bash
python verify_resume.py --pdf output/resume.pdf
```

For development, you can test with different data files:
```bash
python render_resume.py --data custom_data.json --output output/test.pdf
python verify_resume.py --pdf output/test.pdf
```

### Linting/Type Checking

No linting configuration is currently set up. Consider running:
```bash
python -m py_compile render_resume.py
python -m py_compile verify_resume.py
python -m py_compile generate_demo_assets.py
```

## Code Style Guidelines

### Imports

```python
import argparse
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
```

- Standard library imports first, grouped together
- Third-party imports second, separated by a blank line
- Use explicit imports (not `from module import *`)
- Group related imports from the same package

### Formatting

- Use 4-space indentation (no tabs)
- Maximum line length: ~100 characters
- Blank lines between function definitions
- No trailing whitespace
- Use double quotes for strings

### Type Hints

Use modern Python type hints:

```python
def draw_wrapped_text(
    pdf: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    max_width: float,
    font_name: str = "Helvetica",
    font_size: float = 9.0,
    color=COLOR_TEXT,
    leading: float | None = None,
):
```

- Use `float | None` instead of `Optional[float]`
- Use `list[dict]` instead of `List[Dict]`
- Use `str | None` for optional string parameters
- Omit type hints for simple local variables

### Naming Conventions

- **Constants**: `UPPER_SNAKE_CASE` (e.g., `PAGE_WIDTH`, `COLOR_PRIMARY`)
- **Functions**: `snake_case` (e.g., `draw_wrapped_text`, `create_resume_pdf`)
- **Parameters**: `snake_case` (e.g., `font_size`, `max_width`)
- **Variables**: `snake_case` (e.g., `cur_x`, `left_y`)
- **Private helpers**: Prefix with underscore (e.g., `_resolve`)

### Error Handling

- Use explicit exception types:
```python
if not pdf_path.exists():
    raise FileNotFoundError(f"Missing PDF: {pdf_path}")
if pdf_path.stat().st_size == 0:
    raise ValueError(f"Empty PDF file: {pdf_path}")
```

- Provide descriptive error messages with context
- Validate inputs at function entry points
- Let exceptions propagate for unrecoverable errors

### Functions

- Keep functions focused on a single responsibility
- Use descriptive parameter names
- Return early for guard conditions
- Default parameter values should come after required parameters

```python
def draw_section_heading(pdf: canvas.Canvas, title: str, x: float, y: float, width: float):
    # Implementation
    return y - 17  # Return new Y position
```

### Code Organization

- Constants and configuration at the top of the file
- Helper functions before main functions
- Entry point (`main()`) at the bottom with `if __name__ == "__main__"`

### Comments

- Prefer self-documenting code over comments
- Use comments sparingly, only when "why" is not obvious
- No inline comments explaining obvious operations

### PDF Drawing Patterns

When adding new drawing functions:

1. Accept `pdf: canvas.Canvas` as first parameter
2. Accept position coordinates (`x`, `y`) and `width` as needed
3. Return the new Y position after drawing
4. Use color constants from the defined tokens

```python
def draw_custom_element(pdf: canvas.Canvas, data: dict, x: float, y: float, width: float) -> float:
    # Drawing operations
    return y - offset  # Return updated Y position
```

### JSON Data Structure

Resume data is stored in `resume_data.json` with this structure:
- `profile`: name, headline, contact info, initials, profile_image path
- `summary`: text string
- `experience`: list of objects with role, company, period, location, description, bullets
- `education`: list of objects with degree, school, period, location
- `key_achievements`: list of objects with title, description
- `skills`: list of skill strings
- `projects`: list of objects with name, period, location, description, bullets

### Dependencies

- `reportlab==4.2.5`: PDF generation
- `pypdf>=4.3.1`: PDF verification/reading
- `Pillow`: Image generation (used in generate_demo_assets.py)

## File Structure

```
resume/
├── render_resume.py       # Main PDF renderer
├── verify_resume.py       # PDF verification script
├── generate_demo_assets.py # Profile image generator
├── resume_data.json       # Resume content data
├── requirements.txt       # Python dependencies
├── README.md              # Project documentation
├── AGENTS.md              # This file
├── assets/                # Static assets
│   └── mk_profile.png     # Profile image
└── output/                # Generated output
    └── resume.pdf         # Generated resume
```
