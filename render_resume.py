import argparse
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas


PAGE_WIDTH, PAGE_HEIGHT = A4

# Layout grid and spacing tokens
PAGE_MARGIN = 32
MARGIN_X = PAGE_MARGIN
TOP_MARGIN = 34
BOTTOM_MARGIN = 28
COLUMN_GAP = 24
LEFT_COL_RATIO = 0.57

# Color tokens
COLOR_PRIMARY = colors.HexColor("#1E4E97")
COLOR_PRIMARY_DARK = colors.HexColor("#123C7A")
COLOR_ACCENT = colors.HexColor("#44A6FF")
COLOR_ACCENT_LIGHT = colors.HexColor("#EAF4FF")
COLOR_TEXT = colors.HexColor("#2F3442")
COLOR_MUTED = colors.HexColor("#6E7786")
COLOR_SECTION = colors.HexColor("#6A7587")
COLOR_RULE = colors.HexColor("#C9D8EE")
COLOR_BG = colors.HexColor("#DCEEFF")
COLOR_RIGHT_PANEL = colors.HexColor("#F7FBFF")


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
    if not text:
        return y
    effective_leading = leading if leading is not None else font_size + 2
    pdf.setFont(font_name, font_size)
    pdf.setFillColor(color)
    lines = simpleSplit(text, font_name, font_size, max_width)
    for line in lines:
        pdf.drawString(x, y, line)
        y -= effective_leading
    return y


def draw_section_heading(pdf: canvas.Canvas, title: str, x: float, y: float, width: float):
    label = title.upper()
    pdf.setFillColor(COLOR_ACCENT)
    pdf.roundRect(x, y - 3.5, 4.5, 10.5, 2.2, stroke=0, fill=1)
    pdf.setFillColor(COLOR_SECTION)
    pdf.setFont("Helvetica-Bold", 7.6)
    pdf.drawString(x + 8.5, y, label)

    label_w = pdf.stringWidth(label, "Helvetica-Bold", 7.6)
    line_x = x + 8.5 + label_w + 8.5
    if line_x < x + width:
        pdf.setStrokeColor(COLOR_RULE)
        pdf.setLineWidth(0.8)
        pdf.line(line_x, y + 1.1, x + width, y + 1.1)
    return y - 19


def draw_list_item(
    pdf: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    width: float,
    font_size: float = 8.8,
    leading: float = 11.5,
):
    bullet_x = x + 1.6
    bullet_y = y + 2.5
    pdf.setFillColor(COLOR_ACCENT)
    pdf.circle(bullet_x, bullet_y, 1.5, stroke=0, fill=1)
    return (
        draw_wrapped_text(
            pdf,
            text,
            x + 8,
            y,
            width - 8,
            font_name="Helvetica",
            font_size=font_size,
            color=COLOR_TEXT,
            leading=leading,
        )
        - 2.3
    )


def draw_top_and_bottom_background(pdf: canvas.Canvas):
    pdf.saveState()

    # Top-right decorative wave
    top_path = pdf.beginPath()
    top_path.moveTo(PAGE_WIDTH * 0.45, PAGE_HEIGHT)
    top_path.lineTo(PAGE_WIDTH, PAGE_HEIGHT)
    top_path.lineTo(PAGE_WIDTH, PAGE_HEIGHT * 0.83)
    top_path.curveTo(
        PAGE_WIDTH * 0.90,
        PAGE_HEIGHT * 0.86,
        PAGE_WIDTH * 0.74,
        PAGE_HEIGHT * 0.92,
        PAGE_WIDTH * 0.63,
        PAGE_HEIGHT * 0.98,
    )
    top_path.curveTo(
        PAGE_WIDTH * 0.56,
        PAGE_HEIGHT,
        PAGE_WIDTH * 0.50,
        PAGE_HEIGHT,
        PAGE_WIDTH * 0.45,
        PAGE_HEIGHT,
    )
    pdf.setFillColor(COLOR_BG)
    pdf.drawPath(top_path, stroke=0, fill=1)

    # Bottom-left decorative wave
    bottom_path = pdf.beginPath()
    bottom_path.moveTo(0, 0)
    bottom_path.lineTo(PAGE_WIDTH * 0.39, 0)
    bottom_path.curveTo(
        PAGE_WIDTH * 0.31,
        PAGE_HEIGHT * 0.065,
        PAGE_WIDTH * 0.15,
        PAGE_HEIGHT * 0.18,
        0,
        PAGE_HEIGHT * 0.16,
    )
    bottom_path.close()
    pdf.setFillColor(COLOR_BG)
    pdf.drawPath(bottom_path, stroke=0, fill=1)

    # Fine white contour lines for depth
    pdf.setStrokeColor(colors.HexColor("#F4FAFF"))
    pdf.setLineWidth(0.75)
    for offset in (0, 18, 36):
        pdf.arc(-72 + offset, -60 + offset, 230 + offset, 150 + offset, 20, 120)
        pdf.arc(
            PAGE_WIDTH - 278 + offset,
            PAGE_HEIGHT - 145 + offset,
            PAGE_WIDTH + 75 + offset,
            PAGE_HEIGHT + 70 + offset,
            205,
            132,
        )

    pdf.restoreState()


def draw_profile_badge(pdf: canvas.Canvas, initials: str, profile_image: str | None = None):
    center_x = PAGE_WIDTH - MARGIN_X - 34
    center_y = PAGE_HEIGHT - TOP_MARGIN - 37
    radius = 33

    pdf.saveState()
    pdf.setFillColor(colors.HexColor("#BCDFFF"))
    pdf.circle(center_x + 1.8, center_y - 1.8, radius + 1.5, stroke=0, fill=1)
    pdf.restoreState()

    used_image = False
    if profile_image:
        image_path = Path(profile_image)
        if image_path.exists():
            pdf.saveState()
            clip_path = pdf.beginPath()
            clip_path.circle(center_x, center_y, radius)
            pdf.clipPath(clip_path, stroke=0, fill=0)
            pdf.drawImage(
                str(image_path),
                center_x - radius,
                center_y - radius,
                width=radius * 2,
                height=radius * 2,
                mask="auto",
                preserveAspectRatio=True,
                anchor="c",
            )
            pdf.restoreState()
            used_image = True

    if not used_image:
        pdf.setFillColor(COLOR_ACCENT)
        pdf.circle(center_x, center_y, radius, stroke=0, fill=1)
        pdf.setFillColor(colors.HexColor("#08377A"))
        pdf.setFont("Helvetica-Bold", 18)
        text_width = pdf.stringWidth(initials, "Helvetica-Bold", 18)
        pdf.drawString(center_x - text_width / 2, center_y - 6.5, initials)

    pdf.setStrokeColor(colors.white)
    pdf.setLineWidth(1.6)
    pdf.circle(center_x, center_y, radius, stroke=1, fill=0)


def draw_header(pdf: canvas.Canvas, data: dict):
    profile = data["profile"]
    x = MARGIN_X
    y = PAGE_HEIGHT - TOP_MARGIN - 7

    pdf.setFillColor(COLOR_PRIMARY_DARK)
    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawString(x, y, profile["name"])
    y -= 24.5

    y = draw_wrapped_text(
        pdf,
        profile["headline"],
        x,
        y,
        PAGE_WIDTH - 220,
        font_name="Helvetica-Bold",
        font_size=10.8,
        color=COLOR_ACCENT,
        leading=13.6,
    )
    y -= 3

    contact_items = [
        profile.get("phone", ""),
        profile.get("email", ""),
        profile.get("website", ""),
        profile.get("location", ""),
    ]
    contact_line = "  |  ".join([item for item in contact_items if item])
    y = draw_wrapped_text(
        pdf,
        contact_line,
        x,
        y,
        PAGE_WIDTH - 220,
        font_name="Helvetica",
        font_size=8.5,
        color=COLOR_MUTED,
        leading=11,
    )

    divider_y = y - 9
    pdf.setStrokeColor(COLOR_RULE)
    pdf.setLineWidth(0.9)
    pdf.line(MARGIN_X, divider_y, PAGE_WIDTH - MARGIN_X, divider_y)
    return divider_y - 16


def draw_experience_block(pdf: canvas.Canvas, item: dict, x: float, y: float, width: float):
    role = item.get("role", "")
    company = item.get("company", "")
    period = item.get("period", "")
    location = item.get("location", "")

    pdf.setFillColor(COLOR_PRIMARY)
    pdf.setFont("Helvetica-Bold", 11.1)
    y = draw_wrapped_text(
        pdf,
        role,
        x,
        y,
        width,
        font_name="Helvetica-Bold",
        font_size=11.1,
        color=COLOR_PRIMARY,
        leading=13.4,
    )

    meta_parts = [company, period, location]
    meta_line = "  |  ".join([part for part in meta_parts if part])
    y = draw_wrapped_text(
        pdf,
        meta_line,
        x,
        y,
        width,
        font_name="Helvetica-Bold",
        font_size=7.9,
        color=COLOR_MUTED,
        leading=10.1,
    )

    y = draw_wrapped_text(
        pdf,
        item.get("description", ""),
        x,
        y,
        width,
        font_name="Helvetica",
        font_size=8.7,
        color=COLOR_TEXT,
        leading=11.2,
    )

    for bullet in item.get("bullets", []):
        y = draw_list_item(pdf, bullet, x, y, width, font_size=8.8, leading=11.3)

    pdf.setStrokeColor(colors.HexColor("#E7EFFA"))
    pdf.setLineWidth(0.6)
    pdf.line(x, y + 4, x + width, y + 4)
    return y - 9.5


def draw_education_block(pdf: canvas.Canvas, item: dict, x: float, y: float, width: float):
    y = draw_wrapped_text(
        pdf,
        item.get("degree", ""),
        x,
        y,
        width,
        font_name="Helvetica-Bold",
        font_size=10.2,
        color=COLOR_PRIMARY,
        leading=12.4,
    )

    y = draw_wrapped_text(
        pdf,
        item.get("school", ""),
        x,
        y,
        width,
        font_name="Helvetica-Bold",
        font_size=8.7,
        color=COLOR_ACCENT,
        leading=10.8,
    )

    meta = "  |  ".join([p for p in [item.get("period", ""), item.get("location", "")] if p])
    y = draw_wrapped_text(
        pdf,
        meta,
        x,
        y,
        width,
        font_name="Helvetica",
        font_size=7.9,
        color=COLOR_MUTED,
        leading=9.9,
    )
    return y - 8.5


def draw_project_block(pdf: canvas.Canvas, item: dict, x: float, y: float, width: float):
    y = draw_wrapped_text(
        pdf,
        item.get("name", ""),
        x,
        y,
        width,
        font_name="Helvetica-Bold",
        font_size=10.2,
        color=COLOR_PRIMARY,
        leading=12.5,
    )

    meta = "  |  ".join([p for p in [item.get("period", ""), item.get("location", "")] if p])
    y = draw_wrapped_text(
        pdf,
        meta,
        x,
        y,
        width,
        font_name="Helvetica",
        font_size=7.9,
        color=COLOR_MUTED,
        leading=10,
    )

    y = draw_wrapped_text(
        pdf,
        item.get("description", ""),
        x,
        y,
        width,
        font_name="Helvetica",
        font_size=8.7,
        color=COLOR_TEXT,
        leading=11.2,
    )

    for bullet in item.get("bullets", []):
        y = draw_list_item(pdf, bullet, x, y, width, font_size=8.8, leading=11.3)
    return y - 8


def draw_key_achievements(pdf: canvas.Canvas, items: list[dict], x: float, y: float, width: float):
    for item in items:
        tag_h = 12
        pdf.setFillColor(COLOR_ACCENT_LIGHT)
        pdf.roundRect(x, y - tag_h + 2, width * 0.84, tag_h, 3.0, stroke=0, fill=1)
        pdf.setFillColor(COLOR_PRIMARY)
        pdf.setFont("Helvetica-Bold", 9.2)
        title = item.get("title", "")
        pdf.drawString(x + 6.5, y, title)
        y -= 12.4

        y = draw_wrapped_text(
            pdf,
            item.get("description", ""),
            x + 1,
            y,
            width - 1,
            font_name="Helvetica",
            font_size=8.5,
            color=COLOR_TEXT,
            leading=10.9,
        )
        y -= 8
    return y


def draw_skill_chips(pdf: canvas.Canvas, skills: list[str], x: float, y: float, width: float):
    cur_x = x
    cur_y = y
    chip_h = 15

    for skill in skills:
        chip_w = pdf.stringWidth(skill, "Helvetica-Bold", 8.3) + 14
        if cur_x + chip_w > x + width:
            cur_x = x
            cur_y -= chip_h + 6

        pdf.setFillColor(COLOR_ACCENT_LIGHT)
        pdf.roundRect(cur_x, cur_y - chip_h + 3, chip_w, chip_h, 3.5, stroke=0, fill=1)
        pdf.setFillColor(COLOR_PRIMARY)
        pdf.setFont("Helvetica-Bold", 8.3)
        pdf.drawString(cur_x + 7, cur_y - 6.2, skill)
        cur_x += chip_w + 6

    return cur_y - chip_h - 7


def draw_column_guides(pdf: canvas.Canvas, left_x: float, left_w: float, content_top: float):
    divider_x = left_x + left_w + (COLUMN_GAP / 2)
    pdf.setStrokeColor(colors.HexColor("#E5EDF9"))
    pdf.setLineWidth(0.8)
    pdf.line(divider_x, BOTTOM_MARGIN, divider_x, content_top + 2)


def draw_right_column_panel(pdf: canvas.Canvas, right_x: float, right_w: float, content_top: float):
    panel_bottom = BOTTOM_MARGIN
    panel_h = content_top - panel_bottom + 8
    pdf.setFillColor(COLOR_RIGHT_PANEL)
    pdf.roundRect(right_x - 7, panel_bottom, right_w + 12, panel_h, 7, stroke=0, fill=1)


def create_resume_pdf(data: dict, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(output_path), pagesize=A4)
    pdf.setTitle("Resume")

    draw_top_and_bottom_background(pdf)
    header_bottom_y = draw_header(pdf, data)
    draw_profile_badge(
        pdf,
        data["profile"].get("initials", "MK"),
        data["profile"].get("profile_image"),
    )

    available_width = PAGE_WIDTH - (2 * MARGIN_X)
    left_w = (available_width - COLUMN_GAP) * LEFT_COL_RATIO
    right_w = available_width - COLUMN_GAP - left_w
    left_x = MARGIN_X
    right_x = left_x + left_w + COLUMN_GAP
    content_top = header_bottom_y

    draw_column_guides(pdf, left_x, left_w, content_top)

    left_y = content_top
    right_y = content_top

    left_y = draw_section_heading(pdf, "Summary", left_x, left_y, left_w)
    left_y = draw_wrapped_text(
        pdf,
        data.get("summary", ""),
        left_x,
        left_y,
        left_w,
        font_name="Helvetica",
        font_size=9.1,
        color=COLOR_TEXT,
        leading=12,
    )
    left_y -= 12

    left_y = draw_section_heading(pdf, "Experience", left_x, left_y, left_w)
    for item in data.get("experience", []):
        left_y = draw_experience_block(pdf, item, left_x, left_y, left_w)

    left_y = draw_section_heading(pdf, "Education", left_x, left_y, left_w)
    for item in data.get("education", []):
        left_y = draw_education_block(pdf, item, left_x, left_y, left_w)

    right_y = draw_section_heading(pdf, "Key Achievements", right_x, right_y, right_w)
    right_y = draw_key_achievements(pdf, data.get("key_achievements", []), right_x, right_y, right_w)

    right_y = draw_section_heading(pdf, "Skills", right_x, right_y, right_w)
    right_y = draw_skill_chips(pdf, data.get("skills", []), right_x, right_y, right_w)

    right_y = draw_section_heading(pdf, "Projects", right_x, right_y, right_w)
    for item in data.get("projects", []):
        right_y = draw_project_block(pdf, item, right_x, right_y, right_w)

    pdf.showPage()
    pdf.save()


def main():
    parser = argparse.ArgumentParser(description="Render a styled resume PDF from JSON data.")
    parser.add_argument(
        "--data",
        default="resume_data.json",
        help="Path to input JSON file containing resume content.",
    )
    parser.add_argument(
        "--output",
        default="output/resume.pdf",
        help="Path to output PDF file.",
    )
    args = parser.parse_args()

    with open(args.data, "r", encoding="utf-8") as file:
        data = json.load(file)
    create_resume_pdf(data, Path(args.output))
    print(f"Generated: {args.output}")


if __name__ == "__main__":
    main()
