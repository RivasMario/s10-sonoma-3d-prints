"""
generate_hybrid_shave_pony_plans.py
Generates a complete, professional 5-page shop plan PDF for the 8-Part Pack-Flat Shave Pony.
Synthesizes the best of Video-16373, Sea Smoke Shave Pony, and Peter Hersted's portable horse:
- Body-weight anchored straddle seat (zero wobble/tipping)
- Direct 3.5:1 foot stirrup clamp (no wheels, no complex linkages)
- 90-degree self-centering V-groove jaw with leather lining
- 4-position quick-adjust capacity array (1/4" to 4-1/2" stock)
- 3-second pack-flat folding (3-1/2" x 7" x 36" storage bundle)
"""

import os
import sys
import math
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import (
    Drawing, Rect, Line, String, Polygon, Circle, Group
)

# ----------------------------------------------------------------------
# COLOR PALETTE
# ----------------------------------------------------------------------
DARK_CHARCOAL  = colors.Color(0.114, 0.114, 0.114)  # #1D1D1D
MEDIUM_GREY    = colors.Color(0.380, 0.380, 0.380)  # #616161
LIGHT_GREY     = colors.Color(0.750, 0.750, 0.750)
TIMBER_BROWN   = colors.Color(0.541, 0.353, 0.169)  # #8A5A2B
CALLOUT_BG     = colors.Color(0.984, 0.953, 0.894)  # #FBF3E4
CALLOUT_STROKE = colors.Color(0.541, 0.353, 0.169)  # #8A5A2B
TABLE_ALT_BG   = colors.Color(0.965, 0.949, 0.918)  # #F6F2EA
TABLE_GRID     = colors.Color(0.812, 0.776, 0.714)  # #CFC6B6
WOOD_TOP       = colors.Color(0.925, 0.855, 0.725)  # #ECD9B9
WOOD_FRONT     = colors.Color(0.855, 0.745, 0.580)  # #DABF94
WOOD_SIDE      = colors.Color(0.745, 0.620, 0.440)  # #BE9E70
JAW_ACCENT     = colors.Color(0.541, 0.353, 0.169)  # #8A5A2B
METAL_STEEL    = colors.Color(0.480, 0.520, 0.560)  # #7A858F
DIM_LINE_COL   = colors.Color(0.350, 0.350, 0.350)
TAG_BG_WOOD    = colors.Color(0.984, 0.953, 0.894)
TAG_BG_HW      = colors.Color(0.114, 0.114, 0.114)
WHITE          = colors.Color(1.0, 1.0, 1.0)
ACCENT_ORANGE  = colors.Color(0.851, 0.420, 0.153)  # #D96B27

# ----------------------------------------------------------------------
# DRAFTING & ANNOTATION HELPERS
# ----------------------------------------------------------------------
def draw_dim_line(dwg, x1, y1, x2, y2, text, offset=12, is_vert=False):
    """Architectural dimension line with extension lines, end ticks, and centered knockout text."""
    if is_vert:
        x = x1 + offset
        # Witness / extension lines
        if abs(offset) > 3:
            dwg.add(Line(x1, y1, x + (2 if offset > 0 else -2), y1, strokeColor=DIM_LINE_COL, strokeWidth=0.4, strokeDashArray=[2, 2]))
            dwg.add(Line(x2, y2, x + (2 if offset > 0 else -2), y2, strokeColor=DIM_LINE_COL, strokeWidth=0.4, strokeDashArray=[2, 2]))
        # Main dim line
        dwg.add(Line(x, y1, x, y2, strokeColor=DIM_LINE_COL, strokeWidth=0.5))
        # End ticks
        dwg.add(Line(x - 3, y1, x + 3, y1, strokeColor=DIM_LINE_COL, strokeWidth=0.6))
        dwg.add(Line(x - 3, y2, x + 3, y2, strokeColor=DIM_LINE_COL, strokeWidth=0.6))
        ymid = (y1 + y2) / 2
        dwg.add(String(x + (4 if offset > 0 else -4), ymid - 2.5, text, fontName='Helvetica', fontSize=6.5, fillColor=DARK_CHARCOAL, textAnchor='start' if offset > 0 else 'end'))
    else:
        y = y1 + offset
        if abs(offset) > 3:
            dwg.add(Line(x1, y1, x1, y + (2 if offset > 0 else -2), strokeColor=DIM_LINE_COL, strokeWidth=0.4, strokeDashArray=[2, 2]))
            dwg.add(Line(x2, y2, x2, y + (2 if offset > 0 else -2), strokeColor=DIM_LINE_COL, strokeWidth=0.4, strokeDashArray=[2, 2]))
        dwg.add(Line(x1, y, x2, y, strokeColor=DIM_LINE_COL, strokeWidth=0.5))
        dwg.add(Line(x1, y - 3, x1, y + 3, strokeColor=DIM_LINE_COL, strokeWidth=0.6))
        dwg.add(Line(x2, y - 3, x2, y + 3, strokeColor=DIM_LINE_COL, strokeWidth=0.6))
        xmid = (x1 + x2) / 2
        dwg.add(String(xmid, y + (3.5 if offset > 0 else -8.0), text, fontName='Helvetica', fontSize=6.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))

def draw_header_rule(dwg, y=0, width=504):
    dwg.add(Line(0, y, width, y, strokeColor=TIMBER_BROWN, strokeWidth=1.1))

def draw_wood_tag(dwg, x, y, letter):
    """Circled letter tag for wood parts [A] - [G]."""
    dwg.add(Circle(x, y, 7, fillColor=TAG_BG_WOOD, strokeColor=TIMBER_BROWN, strokeWidth=0.9))
    dwg.add(String(x, y - 3.2, letter, fontName='Helvetica-Bold', fontSize=7.5, fillColor=TIMBER_BROWN, textAnchor='middle'))

def draw_hw_tag(dwg, x, y, number_str):
    """Square tag for hardware items [1], [2]."""
    dwg.add(Rect(x - 6.5, y - 6.5, 13, 13, rx=1.5, ry=1.5, fillColor=TAG_BG_HW, strokeColor=None))
    dwg.add(String(x, y - 3.2, number_str, fontName='Helvetica-Bold', fontSize=7.0, fillColor=WHITE, textAnchor='middle'))

# ----------------------------------------------------------------------
# PDF BUILDER
# ----------------------------------------------------------------------
def build_pdf(filename):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=17,
        leading=20,
        textColor=DARK_CHARCOAL,
        spaceAfter=2
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.8,
        leading=11.2,
        textColor=MEDIUM_GREY,
        spaceAfter=6
    )

    page_header_style = ParagraphStyle(
        'PageHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=14,
        textColor=DARK_CHARCOAL,
        spaceAfter=2
    )

    section_heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=12.5,
        textColor=TIMBER_BROWN,
        spaceBefore=5,
        spaceAfter=3
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.0,
        leading=10.5,
        textColor=DARK_CHARCOAL,
        spaceAfter=3
    )

    bullet_style = ParagraphStyle(
        'DocBullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.8,
        leading=10.2,
        textColor=DARK_CHARCOAL,
        spaceAfter=2.5,
        leftIndent=10
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.2,
        leading=9.0,
        textColor=WHITE,
        alignment=1
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.0,
        leading=8.8,
        textColor=DARK_CHARCOAL
    )

    table_cell_center = ParagraphStyle(
        'TableCellCenter',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.0,
        leading=8.8,
        textColor=DARK_CHARCOAL,
        alignment=1
    )

    story = []

    # ==================================================================
    # PAGE 1: COVER, ASSEMBLED 3D ISOMETRIC & KEY SPECIFICATIONS
    # ==================================================================
    story.append(Paragraph("PACK-FLAT SHAVE PONY &mdash; 8-PART MINIMALIST HYBRID", title_style))
    story.append(Paragraph("Body-Weight Anchored Bed &bull; Direct 3.5:1 Foot Stirrup &bull; 90&deg; Centering V-Jaw &bull; 3-Second Pack-Flat Fold", subtitle_style))
    
    hr1 = Drawing(504, 3)
    draw_header_rule(hr1, y=1, width=504)
    story.append(hr1)
    story.append(Spacer(1, 4))

    # Page 1 Main Drawing: Assembled 3D View of Shave Pony straddling a shop stool
    dwg1 = Drawing(504, 275)
    # Background panel
    dwg1.add(Rect(0, 0, 504, 275, rx=4, ry=4, fillColor=colors.Color(0.988, 0.985, 0.975), strokeColor=TABLE_GRID, strokeWidth=0.5))

    # Title label inside drawing
    dwg1.add(String(14, 258, "FIGURE 1.1: ASSEMBLED 3D WORKING PERSPECTIVE (RESTING ON SHOP STOOL)", fontName='Helvetica-Bold', fontSize=8.0, fillColor=TIMBER_BROWN))
    dwg1.add(String(14, 247, "User straddles rear bed [A]; body weight grounds horse. Foot pushes treadle [D] to clamp round/flat stock in V-jaw [C].", fontName='Helvetica', fontSize=7.0, fillColor=MEDIUM_GREY))

    # --- Shop Stool Ghost Lines ---
    # Top seat of stool
    dwg1.add(Polygon([260, 60, 390, 60, 420, 85, 290, 85], fillColor=colors.Color(0.93, 0.93, 0.93), strokeColor=LIGHT_GREY, strokeWidth=0.6))
    dwg1.add(Line(265, 60, 260, 10, strokeColor=LIGHT_GREY, strokeWidth=0.6, strokeDashArray=[2, 2]))
    dwg1.add(Line(385, 60, 390, 10, strokeColor=LIGHT_GREY, strokeWidth=0.6, strokeDashArray=[2, 2]))
    dwg1.add(Line(295, 85, 295, 25, strokeColor=LIGHT_GREY, strokeWidth=0.6, strokeDashArray=[2, 2]))
    dwg1.add(Line(415, 85, 415, 25, strokeColor=LIGHT_GREY, strokeWidth=0.6, strokeDashArray=[2, 2]))
    dwg1.add(String(340, 20, "Shop Stool / Chair Seat", fontName='Helvetica-Oblique', fontSize=6.5, fillColor=LIGHT_GREY, textAnchor='middle'))

    # --- Under-seat Cleat [G] ---
    dwg1.add(Polygon([275, 60, 290, 60, 290, 44, 275, 44], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg1.add(Polygon([290, 60, 310, 75, 310, 59, 290, 44], fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    draw_wood_tag(dwg1, 280, 34, 'G')

    # --- Main Seat Bed Plank [A] ---
    # 36" bed extending from x=80 to x=430
    # Top face
    dwg1.add(Polygon([80, 105, 390, 105, 430, 135, 120, 135], fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    # Front edge
    dwg1.add(Polygon([80, 93, 390, 93, 390, 105, 80, 105], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    # Rear end
    dwg1.add(Polygon([390, 93, 430, 123, 430, 135, 390, 105], fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    # Seat comfort chamfers / tapers
    dwg1.add(Line(310, 105, 380, 108, strokeColor=DARK_CHARCOAL, strokeWidth=0.4, strokeDashArray=[1, 1]))
    draw_wood_tag(dwg1, 360, 118, 'A')
    dwg1.add(String(360, 140, "STRADDLE SEAT ZONE", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN, textAnchor='middle'))
    dwg1.add(String(360, 84, "Body Weight Anchor (160-200 lbs)", fontName='Helvetica-Oblique', fontSize=6.0, fillColor=MEDIUM_GREY, textAnchor='middle'))

    # --- Ramp Incline Cleat [F] & Work Ramp [E] ---
    # Ramp cleat
    dwg1.add(Polygon([105, 105, 140, 105, 140, 118, 105, 118], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    draw_wood_tag(dwg1, 122, 128, 'F')

    # Work Ramp [E] inclined from x=75 up to x=185
    # Ramp top face
    dwg1.add(Polygon([70, 122, 195, 155, 215, 175, 90, 142], fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    # Ramp side face
    dwg1.add(Polygon([70, 112, 195, 145, 195, 155, 70, 122], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    draw_wood_tag(dwg1, 145, 142, 'E')

    # Workpiece billet under jaw
    dwg1.add(Polygon([60, 150, 190, 185, 202, 197, 72, 162], fillColor=colors.Color(0.88, 0.92, 0.82), strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg1.add(Polygon([60, 142, 190, 177, 190, 185, 60, 150], fillColor=colors.Color(0.78, 0.82, 0.72), strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg1.add(String(100, 178, "Workpiece Billet", fontName='Helvetica-Bold', fontSize=6.0, fillColor=DARK_CHARCOAL, textAnchor='middle'))

    # Far Swing Arm [B1] (partially seen behind)
    dwg1.add(Polygon([175, 45, 190, 45, 215, 230, 200, 230], fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.5))

    # --- Near Swing Arm [B2] (front) ---
    # Pivoting arm from bottom treadle up past jaw
    dwg1.add(Polygon([145, 30, 162, 30, 185, 225, 168, 225], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    dwg1.add(Polygon([162, 30, 172, 38, 195, 233, 185, 225], fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    # Multi-position hole array (4 holes)
    for hy in [165, 180, 195, 210]:
        dwg1.add(Circle(176, hy, 2.5, fillColor=WHITE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    draw_wood_tag(dwg1, 154, 185, 'B')

    # Main Pivot Pin [1]
    dwg1.add(Circle(160, 105, 3.8, fillColor=METAL_STEEL, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    draw_hw_tag(dwg1, 175, 105, '1')

    # --- Clamp Jaw Block [C] (with V-Groove) ---
    # Spans between twin arms
    dwg1.add(Polygon([158, 215, 198, 245, 218, 245, 178, 215], fillColor=JAW_ACCENT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    dwg1.add(Polygon([158, 202, 198, 232, 198, 245, 158, 215], fillColor=colors.Color(0.42, 0.27, 0.12), strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    # V-groove notch indication on jaw underside
    dwg1.add(Line(174, 205, 178, 210, strokeColor=ACCENT_ORANGE, strokeWidth=1.0))
    dwg1.add(Line(178, 210, 182, 206, strokeColor=ACCENT_ORANGE, strokeWidth=1.0))
    draw_wood_tag(dwg1, 212, 228, 'C')
    dwg1.add(String(225, 226, "90-deg V-Jaw w/ Leather", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN))

    # --- Foot Treadle Bar [D] ---
    # Spans at the bottom of the arms
    dwg1.add(Polygon([135, 25, 175, 25, 190, 36, 150, 36], fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    dwg1.add(Polygon([135, 16, 175, 16, 175, 25, 135, 25], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    dwg1.add(Polygon([175, 16, 190, 27, 190, 36, 175, 25], fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    draw_wood_tag(dwg1, 120, 22, 'D')
    dwg1.add(String(120, 10, "Wide Foot Treadle (No Wheels)", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # Foot force vector arrow
    dwg1.add(Line(160, 48, 160, 30, strokeColor=ACCENT_ORANGE, strokeWidth=1.5))
    dwg1.add(Polygon([157, 34, 163, 34, 160, 28], fillColor=ACCENT_ORANGE, strokeColor=None))
    dwg1.add(String(165, 42, "Foot Push", fontName='Helvetica-Bold', fontSize=6.5, fillColor=ACCENT_ORANGE))

    # Clamp clamping force vector on workpiece
    dwg1.add(Line(180, 222, 176, 204, strokeColor=ACCENT_ORANGE, strokeWidth=1.5))
    dwg1.add(Polygon([173, 208, 179, 207, 176, 202], fillColor=ACCENT_ORANGE, strokeColor=None))
    dwg1.add(String(190, 210, "3.5x Clamping Force", fontName='Helvetica-Bold', fontSize=6.5, fillColor=ACCENT_ORANGE))

    # Drawknife pull force vector
    dwg1.add(Line(75, 145, 105, 145, strokeColor=TIMBER_BROWN, strokeWidth=1.2))
    dwg1.add(Polygon([101, 143, 101, 147, 106, 145], fillColor=TIMBER_BROWN, strokeColor=None))
    dwg1.add(String(90, 150, "Drawknife Pull", fontName='Helvetica-Bold', fontSize=6.0, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # Dimension lines on 3D view
    draw_dim_line(dwg1, 80, 84, 390, 84, "36\" Bed Length", offset=-8, is_vert=False)
    draw_dim_line(dwg1, 442, 93, 442, 235, "14\" Working Height", offset=6, is_vert=True)

    story.append(dwg1)
    story.append(Spacer(1, 4))

    # Specifications Table & Materials Box
    specs_data = [
        [
            Paragraph("<b>Parameter</b>", table_header_style),
            Paragraph("<b>Specification</b>", table_header_style),
            Paragraph("<b>Engineering Function &amp; Advantage</b>", table_header_style)
        ],
        [
            Paragraph("<b>Overall Footprint</b>", table_cell_style),
            Paragraph("36\" L &times; 9\" W &times; 28\" H", table_cell_center),
            Paragraph("Straddles any chair, bench, or tailgate. Compact footprint fits inside any vehicle.", table_cell_style)
        ],
        [
            Paragraph("<b>Pack-Flat Size</b>", table_cell_style),
            Paragraph("36\" L &times; 7\" W &times; 3-1/2\" D", table_cell_center),
            Paragraph("Collapses in 3 seconds by releasing one pin. Slips behind truck seats or hangs flat on wall.", table_cell_style)
        ],
        [
            Paragraph("<b>Body-Weight Anchor</b>", table_cell_style),
            Paragraph("160 &ndash; 200+ lbs Grounding", table_cell_center),
            Paragraph("Operator sits on rear bed [A]. Total resistance against tipping, skidding, or lifting.", table_cell_style)
        ],
        [
            Paragraph("<b>Foot Clamping Ratio</b>", table_cell_style),
            Paragraph("3.5 : 1 Force Multiplication", table_cell_center),
            Paragraph("Direct stirrup geometry: a 15 lb foot tap generates ~52 lbs of rock-solid holding power.", table_cell_style)
        ],
        [
            Paragraph("<b>Capacity Range</b>", table_cell_style),
            Paragraph("1/4\" to 4-1/2\" Diameter", table_cell_center),
            Paragraph("4-position paired pivot array accepts thin arrow shafts up to heavy split greenwood billets.", table_cell_style)
        ],
        [
            Paragraph("<b>90&deg; V-Groove Jaw</b>", table_cell_style),
            Paragraph("Centered V-Notch + Leather", table_cell_center),
            Paragraph("Locks round turnings, spindles, and axe handles dead-center without slipping or rolling.", table_cell_style)
        ],
        [
            Paragraph("<b>Part Count &amp; Hardware</b>", table_cell_style),
            Paragraph("8 Wood Parts, 2 Pins", table_cell_center),
            Paragraph("Minimalist design: maximum rigidity, zero loose linkages, zero wheels to jam or scuff.", table_cell_style)
        ]
    ]

    spec_table = Table(specs_data, colWidths=[105, 125, 274])
    spec_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TIMBER_BROWN),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, TABLE_GRID),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, TABLE_ALT_BG]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(spec_table)

    # ==================================================================
    # PAGE 2: KINEMATICS, FOLDING ACTION & EXPLODED ASSEMBLY
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("PACK-FLAT SHAVE PONY &mdash; kinematics &amp; exploded assembly", page_header_style))
    
    hr2 = Drawing(504, 3)
    draw_header_rule(hr2, y=1, width=504)
    story.append(hr2)
    story.append(Spacer(1, 4))

    # Drawing 2: Deployed vs Pack-Flat Folded + Exploded Callout
    dwg2 = Drawing(504, 300)
    dwg2.add(Rect(0, 0, 504, 300, rx=4, ry=4, fillColor=colors.Color(0.988, 0.985, 0.975), strokeColor=TABLE_GRID, strokeWidth=0.5))

    # Header in drawing
    dwg2.add(String(14, 286, "FIGURE 2.1: DEPLOYED WORKING KINEMATICS VS. 3-SECOND PACK-FLAT FOLD", fontName='Helvetica-Bold', fontSize=8.0, fillColor=TIMBER_BROWN))

    # --- TOP SUB-DIAGRAM: DEPLOYED KINEMATICS ---
    dwg2.add(Rect(12, 160, 235, 115, rx=3, ry=3, fillColor=WHITE, strokeColor=TABLE_GRID, strokeWidth=0.5))
    dwg2.add(String(18, 263, "A) DEPLOYED WORKING MODE", fontName='Helvetica-Bold', fontSize=7.2, fillColor=DARK_CHARCOAL))
    
    # Simple crisp 2D kinematic schematic
    # Bench Bed [A] horizontal
    dwg2.add(Rect(30, 205, 195, 12, fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    draw_wood_tag(dwg2, 195, 211, 'A')
    # Under-seat cleat [G]
    dwg2.add(Rect(140, 195, 12, 10, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    draw_wood_tag(dwg2, 146, 186, 'G')
    dwg2.add(String(146, 176, "Chair Rim Stop", fontName='Helvetica', fontSize=5.5, fillColor=MEDIUM_GREY, textAnchor='middle'))

    # Ramp Incline Cleat [F] & Ramp [E]
    dwg2.add(Polygon([65, 217, 80, 217, 80, 227], fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg2.add(Polygon([45, 217, 105, 235, 103, 242, 45, 224], fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    draw_wood_tag(dwg2, 60, 232, 'E')

    # Stirrup Arm [B]
    dwg2.add(Polygon([85, 172, 94, 172, 86, 255, 77, 255], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    # Main pivot [1]
    dwg2.add(Circle(86, 211, 3.0, fillColor=METAL_STEEL, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    draw_hw_tag(dwg2, 98, 211, '1')

    # Clamp Head [C]
    dwg2.add(Rect(70, 246, 20, 10, fillColor=JAW_ACCENT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    draw_wood_tag(dwg2, 62, 251, 'C')

    # Foot Treadle [D]
    dwg2.add(Rect(80, 168, 18, 8, rx=1, ry=1, fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    draw_wood_tag(dwg2, 114, 172, 'D')

    # Leverage annotations
    dwg2.add(Line(115, 211, 115, 251, strokeColor=ACCENT_ORANGE, strokeWidth=0.8))
    dwg2.add(String(120, 231, "b = 5-1/2\"", fontName='Helvetica-Bold', fontSize=6.0, fillColor=ACCENT_ORANGE))
    dwg2.add(Line(115, 172, 115, 211, strokeColor=ACCENT_ORANGE, strokeWidth=0.8))
    dwg2.add(String(120, 191, "a = 19\"", fontName='Helvetica-Bold', fontSize=6.0, fillColor=ACCENT_ORANGE))
    dwg2.add(String(16, 173, "Leverage: 3.5 : 1", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN))
    dwg2.add(String(16, 164, "a = 19\", b = 5-1/2\"", fontName='Helvetica', fontSize=5.8, fillColor=MEDIUM_GREY))

    # --- TOP RIGHT SUB-DIAGRAM: PACK-FLAT FOLDED MODE ---
    dwg2.add(Rect(257, 160, 235, 115, rx=3, ry=3, fillColor=WHITE, strokeColor=TABLE_GRID, strokeWidth=0.5))
    dwg2.add(String(263, 263, "B) PACK-FLAT FOLDED MODE (3-1/2\" TOTAL THICKNESS)", fontName='Helvetica-Bold', fontSize=7.2, fillColor=DARK_CHARCOAL))
    
    # Bed plank lying flat
    dwg2.add(Rect(270, 215, 205, 12, fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg2.add(String(420, 219, "Bed [A]", fontName='Helvetica-Bold', fontSize=6.2, fillColor=WHITE))

    # Ramp [E] folded down flat on top of bed
    dwg2.add(Rect(270, 227, 95, 10, fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg2.add(String(315, 230, "Ramp [E] flat", fontName='Helvetica', fontSize=5.8, fillColor=DARK_CHARCOAL, textAnchor='middle'))

    # Stirrup arms [B] folded forward collinear with bed
    dwg2.add(Rect(270, 203, 175, 12, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg2.add(String(360, 206, "Stirrup Frame [B+C+D] folds flush", fontName='Helvetica-Bold', fontSize=6.0, fillColor=WHITE, textAnchor='middle'))
    # Jaw block at left end
    dwg2.add(Rect(262, 201, 15, 16, fillColor=JAW_ACCENT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    # Foot treadle at right end
    dwg2.add(Rect(437, 201, 14, 16, fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))

    # Dimension showing slim 3-1/2" thickness
    draw_dim_line(dwg2, 255, 201, 255, 237, "3-1/2\"", offset=-6, is_vert=True)
    draw_dim_line(dwg2, 262, 185, 475, 185, "36\" Stowed Length", offset=-5, is_vert=False)
    dwg2.add(String(370, 166, "Slides behind truck seat or hangs on 1 hook", fontName='Helvetica-Oblique', fontSize=6.2, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # --- BOTTOM SUB-DIAGRAM: EXPLODED VIEW WITH CALLOUT TAGS ---
    dwg2.add(Rect(12, 10, 480, 142, rx=3, ry=3, fillColor=WHITE, strokeColor=TABLE_GRID, strokeWidth=0.5))
    dwg2.add(String(18, 140, "C) EXPLODED ASSEMBLY VIEW WITH PART TAGS", fontName='Helvetica-Bold', fontSize=7.2, fillColor=TIMBER_BROWN))

    # Bed [A] in center
    dwg2.add(Polygon([100, 65, 340, 65, 360, 80, 120, 80], fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg2.add(Polygon([100, 55, 340, 55, 340, 65, 100, 65], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    draw_wood_tag(dwg2, 310, 72, 'A')

    # Cleat [G] dropped below bed
    dwg2.add(Rect(260, 25, 45, 12, fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg2.add(Line(282, 37, 282, 55, strokeColor=MEDIUM_GREY, strokeWidth=0.5, strokeDashArray=[2, 2]))
    draw_wood_tag(dwg2, 250, 31, 'G')

    # Ramp Incline Cleat [F]
    dwg2.add(Rect(120, 78, 30, 10, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    draw_wood_tag(dwg2, 135, 96, 'F')

    # Ramp [E] lifted above bed
    dwg2.add(Polygon([60, 95, 160, 95, 175, 110, 75, 110], fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg2.add(Polygon([60, 88, 160, 88, 160, 95, 60, 95], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg2.add(Line(110, 88, 110, 75, strokeColor=MEDIUM_GREY, strokeWidth=0.5, strokeDashArray=[2, 2]))
    draw_wood_tag(dwg2, 50, 102, 'E')

    # Clamp Jaw [C] exploded upwards
    dwg2.add(Rect(130, 118, 42, 16, rx=1, ry=1, fillColor=JAW_ACCENT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg2.add(Line(151, 118, 151, 105, strokeColor=MEDIUM_GREY, strokeWidth=0.5, strokeDashArray=[2, 2]))
    draw_wood_tag(dwg2, 182, 126, 'C')

    # Near Swing Arm [B2] pulled forward
    dwg2.add(Polygon([135, 20, 146, 20, 158, 125, 147, 125], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    draw_wood_tag(dwg2, 130, 70, 'B')

    # Far Swing Arm [B1] pulled backward
    dwg2.add(Polygon([175, 35, 186, 35, 198, 135, 187, 135], fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.5))

    # Main Pin [1] through arms and bed
    dwg2.add(Line(115, 60, 215, 60, strokeColor=METAL_STEEL, strokeWidth=2.0))
    dwg2.add(Circle(115, 60, 4.0, fillColor=METAL_STEEL, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg2.add(Circle(215, 60, 4.0, fillColor=WHITE, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    draw_hw_tag(dwg2, 228, 60, '1')

    # Foot Treadle [D] exploded downward
    dwg2.add(Rect(125, 6, 60, 10, rx=2, ry=2, fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg2.add(Line(140, 16, 140, 20, strokeColor=MEDIUM_GREY, strokeWidth=0.5, strokeDashArray=[2, 2]))
    dwg2.add(Line(175, 16, 175, 35, strokeColor=MEDIUM_GREY, strokeWidth=0.5, strokeDashArray=[2, 2]))
    draw_wood_tag(dwg2, 115, 11, 'D')

    story.append(dwg2)
    story.append(Spacer(1, 4))

    # Exploded Parts Reference Table
    parts_data = [
        [
            Paragraph("<b>Tag</b>", table_header_style),
            Paragraph("<b>Part Description</b>", table_header_style),
            Paragraph("<b>Qty</b>", table_header_style),
            Paragraph("<b>Finished Dimensions</b>", table_header_style),
            Paragraph("<b>Kinematic Role &amp; Joinery</b>", table_header_style)
        ],
        [
            Paragraph("<b>[A]</b>", table_cell_center),
            Paragraph("Main Seat Bed Plank", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("1-1/2\" &times; 7\" &times; 36\"", table_cell_center),
            Paragraph("Spine &amp; seat. Carver sits on rear 20\"; bored with 9/16\" main pivot hole.", table_cell_style)
        ],
        [
            Paragraph("<b>[B]</b>", table_cell_center),
            Paragraph("Twin Stirrup Swing Arms", table_cell_style),
            Paragraph("2", table_cell_center),
            Paragraph("1-1/8\" &times; 2-1/2\" &times; 28\"", table_cell_center),
            Paragraph("Flank the bed. 4 paired height adjustment holes (1-1/8\" spacing); carry jaw &amp; treadle.", table_cell_style)
        ],
        [
            Paragraph("<b>[C]</b>", table_cell_center),
            Paragraph("V-Groove Clamp Head", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("2-1/2\" &times; 3-1/2\" &times; 7\"", table_cell_center),
            Paragraph("Hardwood head; 90&deg; V-groove centered on bottom face; lined with 5 oz tooling leather.", table_cell_style)
        ],
        [
            Paragraph("<b>[D]</b>", table_cell_center),
            Paragraph("Foot Treadle Bar", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("1-1/2\" &times; 2\" &times; 9\"", table_cell_center),
            Paragraph("Wide foot rest; mortised/screwed to arm bottoms; radiused edges for boot comfort.", table_cell_style)
        ],
        [
            Paragraph("<b>[E]</b>", table_cell_center),
            Paragraph("Adjustable Work Ramp", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("1-1/2\" &times; 5\" &times; 16\"", table_cell_center),
            Paragraph("Anvil surface supporting wood; pivots on rear pin or rests on incline cleat [F].", table_cell_style)
        ],
        [
            Paragraph("<b>[F]</b>", table_cell_center),
            Paragraph("Ramp Incline Cleat", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("1-1/2\" &times; 1-1/2\" &times; 5\"", table_cell_center),
            Paragraph("Sets working angle at ~14&deg;; glued &amp; screwed to bed or slotted for dual positions.", table_cell_style)
        ],
        [
            Paragraph("<b>[G]</b>", table_cell_center),
            Paragraph("Under-Seat Bench Stop", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("1-1/2\" &times; 2\" &times; 7\"", table_cell_center),
            Paragraph("Glued &amp; screwed under bed at 20\" mark; catches stool front to prevent slide-forward.", table_cell_style)
        ],
        [
            Paragraph("<b>[1]</b>", table_cell_center),
            Paragraph("Main Stirrup Pivot Pin", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("1/2\"-13 &times; 8\" Hex Bolt / Pin", table_cell_center),
            Paragraph("Grade 5 steel pin with 2 fender washers + wing nut / quick-release hitch clip.", table_cell_style)
        ]
    ]

    parts_table = Table(parts_data, colWidths=[32, 115, 25, 118, 214])
    parts_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TIMBER_BROWN),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, TABLE_GRID),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, TABLE_ALT_BG]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(parts_table)

    # ==================================================================
    # PAGE 3: DIMENSIONED ORTHOGRAPHIC ELEVATIONS & V-GROOVE DETAIL
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("PACK-FLAT SHAVE PONY &mdash; dimensioned shop drawings", page_header_style))
    
    hr3 = Drawing(504, 3)
    draw_header_rule(hr3, y=1, width=504)
    story.append(hr3)
    story.append(Spacer(1, 4))

    # Page 3 Drawings: Orthographic side, front, top and V-Groove detail
    dwg3 = Drawing(504, 380)
    dwg3.add(Rect(0, 0, 504, 380, rx=4, ry=4, fillColor=colors.Color(0.988, 0.985, 0.975), strokeColor=TABLE_GRID, strokeWidth=0.5))

    # Title label
    dwg3.add(String(14, 366, "FIGURE 3.1: FULLY DIMENSIONED ORTHOGRAPHIC ELEVATIONS (INCHES)", fontName='Helvetica-Bold', fontSize=8.0, fillColor=TIMBER_BROWN))

    # --- VIEW 1: SIDE ELEVATION (LEFT) ---
    dwg3.add(Rect(14, 155, 300, 195, rx=3, ry=3, fillColor=WHITE, strokeColor=TABLE_GRID, strokeWidth=0.5))
    dwg3.add(String(20, 338, "SIDE ELEVATION (WORKING POSITION)", fontName='Helvetica-Bold', fontSize=7.0, fillColor=DARK_CHARCOAL))

    # Main Bed [A] profile (36" long represented as 200 pt)
    bx = 28
    by = 228
    dwg3.add(Rect(bx, by, 200, 11, fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    # Seat comfort radius on top rear
    dwg3.add(Line(bx + 200, by + 11, bx + 195, by + 11, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))

    # Under-seat Stop Cleat [G] (at 20" mark from front = 111 pt from bx)
    dwg3.add(Rect(bx + 111, by - 12, 12, 12, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg3.add(String(bx + 117, by - 18, "[G]", fontName='Helvetica-Bold', fontSize=6.0, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # Ramp Incline Cleat [F] (at 10" mark = 55 pt from bx)
    dwg3.add(Rect(bx + 55, by + 11, 10, 10, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg3.add(String(bx + 60, by + 24, "[F]", fontName='Helvetica-Bold', fontSize=6.0, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # Work Ramp [E] (inclined ~14 degrees from bx+8 up to bx+95)
    dwg3.add(Polygon([bx + 8, by + 11, bx + 95, by + 34, bx + 93, by + 44, bx + 8, by + 21], fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    dwg3.add(String(bx + 48, by + 32, "Work Ramp [E] (14-deg)", fontName='Helvetica-Bold', fontSize=5.8, fillColor=DARK_CHARCOAL))

    # Stirrup Swing Arm [B] (pivots at bx+44, by+5.5)
    dwg3.add(Polygon([bx + 37, by - 52, bx + 51, by - 52, bx + 47, by + 78, bx + 33, by + 78], fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    # 4 adjustment holes in arm top
    for hy in [by + 45, by + 53, by + 61, by + 69]:
        dwg3.add(Circle(bx + 40, hy, 1.8, fillColor=WHITE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))

    # Main pivot pin [1]
    dwg3.add(Circle(bx + 44, by + 5.5, 3.2, fillColor=METAL_STEEL, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))

    # Clamp Jaw [C] at top of arms
    dwg3.add(Rect(bx + 20, by + 72, 26, 16, rx=1, ry=1, fillColor=JAW_ACCENT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    # V-notch profile on bottom
    dwg3.add(Line(bx + 28, by + 72, bx + 33, by + 77, strokeColor=ACCENT_ORANGE, strokeWidth=0.8))
    dwg3.add(Line(bx + 33, by + 77, bx + 38, by + 72, strokeColor=ACCENT_ORANGE, strokeWidth=0.8))
    dwg3.add(String(bx + 33, by + 91, "Jaw [C]", fontName='Helvetica-Bold', fontSize=6.2, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # Foot Treadle [D] at bottom of arms
    dwg3.add(Rect(bx + 34, by - 62, 18, 12, rx=2, ry=2, fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    dwg3.add(String(bx + 43, by - 69, "Treadle [D]", fontName='Helvetica-Bold', fontSize=6.0, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # Dimensions on Side Elevation
    draw_dim_line(dwg3, bx, by, bx + 44, by, "8\" Pivot", offset=-14, is_vert=False)
    draw_dim_line(dwg3, bx, by, bx + 111, by, "20\" Carver", offset=-28, is_vert=False)
    draw_dim_line(dwg3, bx, by, bx + 200, by, "36\" Bed Length", offset=-42, is_vert=False)
    
    draw_dim_line(dwg3, bx + 205, by - 52, bx + 205, by + 78, "28\" Arm Height", offset=6, is_vert=True)
    draw_dim_line(dwg3, bx + 205, by + 5.5, bx + 205, by + 78, "9\" Throat", offset=15, is_vert=True)
    draw_dim_line(dwg3, bx + 205, by - 52, bx + 205, by + 5.5, "19\" Lever", offset=15, is_vert=True)

    # --- VIEW 2: FRONT ELEVATION (TOP RIGHT) ---
    dwg3.add(Rect(322, 195, 170, 155, rx=3, ry=3, fillColor=WHITE, strokeColor=TABLE_GRID, strokeWidth=0.5))
    dwg3.add(String(328, 338, "FRONT ELEVATION (LOOKING REARWARD)", fontName='Helvetica-Bold', fontSize=7.0, fillColor=DARK_CHARCOAL))

    fx = 385
    fy = 260
    # Main Bed [A] end cross section (7" wide = 42 pt, 1-1/2" thick = 9 pt)
    dwg3.add(Rect(fx - 21, fy, 42, 9, fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    dwg3.add(String(fx, fy + 2.5, "Bed 7\"", fontName='Helvetica', fontSize=5.5, fillColor=WHITE, textAnchor='middle'))

    # Twin Stirrup Arms [B1, B2] flanking the bed (each 1-1/8" thick = 7 pt)
    # Left arm
    dwg3.add(Rect(fx - 29, fy - 40, 7, 95, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    # Right arm
    dwg3.add(Rect(fx + 22, fy - 40, 7, 95, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))

    # Main Pivot Pin [1] through both arms and bed
    dwg3.add(Line(fx - 34, fy + 4.5, fx + 34, fy + 4.5, strokeColor=METAL_STEEL, strokeWidth=1.8))
    dwg3.add(Circle(fx - 34, fy + 4.5, 3.0, fillColor=METAL_STEEL, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg3.add(Circle(fx + 34, fy + 4.5, 3.0, fillColor=WHITE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))

    # Clamp Jaw [C] across top of arms (7" wide = 42 pt)
    dwg3.add(Rect(fx - 21, fy + 45, 42, 14, rx=1, ry=1, fillColor=JAW_ACCENT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    # 90-degree V-groove notch in center
    dwg3.add(Polygon([fx - 6, fy + 45, fx + 6, fy + 45, fx, fy + 51], fillColor=WHITE, strokeColor=ACCENT_ORANGE, strokeWidth=0.8))
    dwg3.add(String(fx, fy + 53, "Jaw [C]", fontName='Helvetica-Bold', fontSize=6.0, fillColor=WHITE, textAnchor='middle'))

    # Foot Treadle [D] spanning bottom (9" wide = 54 pt)
    dwg3.add(Rect(fx - 27, fy - 46, 54, 9, rx=2, ry=2, fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    dwg3.add(String(fx, fy - 43, "Treadle [D] 9\"", fontName='Helvetica-Bold', fontSize=5.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))

    # Front dims
    draw_dim_line(dwg3, fx - 21, fy + 62, fx + 21, fy + 62, "7\" Jaw", offset=4, is_vert=False)
    draw_dim_line(dwg3, fx - 27, fy - 48, fx + 27, fy - 48, "9\" Treadle Span", offset=-5, is_vert=False)

    # --- VIEW 3: TOP PLAN VIEW (BOTTOM LEFT) ---
    dwg3.add(Rect(14, 12, 300, 135, rx=3, ry=3, fillColor=WHITE, strokeColor=TABLE_GRID, strokeWidth=0.5))
    dwg3.add(String(20, 134, "TOP PLAN VIEW (SEAT BED & CONTOUR RELIEF)", fontName='Helvetica-Bold', fontSize=7.0, fillColor=DARK_CHARCOAL))

    tx = 35
    ty = 45
    # Bed outline with comfort tapers
    # Front is 7" wide, middle tapers to 5-1/2" for leg straddle, rear expands to 7" for seat
    dwg3.add(Polygon([
        tx, ty + 10,
        tx + 60, ty + 10,
        tx + 110, ty + 16,
        tx + 220, ty + 16,
        tx + 220, ty + 56,
        tx + 110, ty + 56,
        tx + 60, ty + 62,
        tx, ty + 62
    ], fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))

    # Centerline
    dwg3.add(Line(tx - 5, ty + 36, tx + 225, ty + 36, strokeColor=DIM_LINE_COL, strokeWidth=0.4, strokeDashArray=[4, 2]))

    # Work Ramp [E] pocket
    dwg3.add(Rect(tx + 5, ty + 16, 85, 40, fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg3.add(String(tx + 47, ty + 34, "Ramp Bed [E] (5\" W)", fontName='Helvetica-Bold', fontSize=6.0, fillColor=WHITE, textAnchor='middle'))

    # Twin arms passing by sides
    dwg3.add(Rect(tx + 45, ty + 3, 10, 6, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg3.add(Rect(tx + 45, ty + 63, 10, 6, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))

    # Seat area hatched label
    dwg3.add(String(tx + 165, ty + 34, "CARVER STRADDLE SEAT (7\" x 18\")", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN, textAnchor='middle'))
    dwg3.add(String(tx + 165, ty + 24, "Smooth rounded edges for comfort", fontName='Helvetica-Oblique', fontSize=5.5, fillColor=MEDIUM_GREY, textAnchor='middle'))

    # Top plan dims
    draw_dim_line(dwg3, tx, ty + 70, tx + 220, ty + 70, "36\" Overall Length", offset=4, is_vert=False)
    draw_dim_line(dwg3, tx + 225, ty + 16, tx + 225, ty + 56, "7\" Seat W", offset=8, is_vert=True)
    draw_dim_line(dwg3, tx - 6, ty + 16, tx - 6, ty + 56, "5\" Ramp W", offset=-8, is_vert=True)

    # --- VIEW 4: DETAIL CIRCLE - 90-DEGREE V-GROOVE CLAMP JAW (BOTTOM RIGHT) ---
    dwg3.add(Rect(322, 12, 170, 175, rx=3, ry=3, fillColor=WHITE, strokeColor=TABLE_GRID, strokeWidth=0.5))
    dwg3.add(String(328, 174, "DETAIL: 90-DEG V-GROOVE PROFILE", fontName='Helvetica-Bold', fontSize=7.0, fillColor=TIMBER_BROWN))

    # Large Detail circle
    cx = 407
    cy = 88
    dwg3.add(Circle(cx, cy, 52, fillColor=colors.Color(0.995, 0.99, 0.98), strokeColor=TIMBER_BROWN, strokeWidth=1.0))

    # Clamp Jaw cross section inside circle
    # Jaw block: 3-1/2" wide x 2-1/2" thick
    dwg3.add(Polygon([cx - 40, cy + 22, cx + 40, cy + 22, cx + 40, cy - 10, cx + 18, cy - 10, cx, cy + 8, cx - 18, cy - 10, cx - 40, cy - 10], fillColor=JAW_ACCENT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    # Leather pad lining V-groove
    dwg3.add(Polygon([cx - 18, cy - 10, cx, cy + 8, cx + 18, cy - 10, cx + 18, cy - 13, cx, cy + 5, cx - 18, cy - 13], fillColor=colors.Color(0.38, 0.22, 0.10), strokeColor=DARK_CHARCOAL, strokeWidth=0.5))

    # Round workpiece seated in V-notch
    dwg3.add(Circle(cx, cy - 8, 14, fillColor=colors.Color(0.88, 0.92, 0.82), strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    dwg3.add(String(cx, cy - 10, "Round Stock", fontName='Helvetica-Bold', fontSize=5.0, fillColor=DARK_CHARCOAL, textAnchor='middle'))

    # V-Groove angle leader lines
    dwg3.add(Line(cx - 24, cy - 16, cx, cy + 8, strokeColor=ACCENT_ORANGE, strokeWidth=0.6, strokeDashArray=[2, 2]))
    dwg3.add(Line(cx + 24, cy - 16, cx, cy + 8, strokeColor=ACCENT_ORANGE, strokeWidth=0.6, strokeDashArray=[2, 2]))
    dwg3.add(String(cx, cy + 12, "90-deg V-Notch", fontName='Helvetica-Bold', fontSize=6.0, fillColor=ACCENT_ORANGE, textAnchor='middle'))
    dwg3.add(String(cx, cy - 28, "5 oz Vegetable-Tanned Leather", fontName='Helvetica', fontSize=5.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    dwg3.add(String(cx, cy - 36, "(Glued rough-side out with contact cement)", fontName='Helvetica-Oblique', fontSize=5.0, fillColor=MEDIUM_GREY, textAnchor='middle'))

    story.append(dwg3)

    # ==================================================================
    # PAGE 4: MASTER CUT LIST, BOARD LAYOUT & HOLE SCHEDULE
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("PACK-FLAT SHAVE PONY &mdash; cut list, stock layout &amp; hole schedule", page_header_style))
    
    hr4 = Drawing(504, 3)
    draw_header_rule(hr4, y=1, width=504)
    story.append(hr4)
    story.append(Spacer(1, 4))

    story.append(Paragraph("Master Bill of Materials &amp; Cut List (8 Solid Wood Parts)", section_heading_style))

    cutlist_data = [
        [
            Paragraph("<b>Part</b>", table_header_style),
            Paragraph("<b>Description</b>", table_header_style),
            Paragraph("<b>Qty</b>", table_header_style),
            Paragraph("<b>Nominal Stock</b>", table_header_style),
            Paragraph("<b>Finished Size (T &times; W &times; L)</b>", table_header_style),
            Paragraph("<b>Material</b>", table_header_style),
            Paragraph("<b>Machining &amp; Joinery Instructions</b>", table_header_style)
        ],
        [
            Paragraph("<b>[A]</b>", table_cell_center),
            Paragraph("Main Seat Bed Plank", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("2&times;8 or 6/4 Ash", table_cell_center),
            Paragraph("1-1/2\" &times; 7\" &times; 36\"", table_cell_center),
            Paragraph("Ash / Maple / Pine", table_cell_style),
            Paragraph("Bore 9/16\" pivot hole 8\" from front, 3/4\" up from bottom. Taper straddle waist to 5-1/2\". Round rear seat edges.", table_cell_style)
        ],
        [
            Paragraph("<b>[B]</b>", table_cell_center),
            Paragraph("Twin Stirrup Arms", table_cell_style),
            Paragraph("2", table_cell_center),
            Paragraph("5/4 &times; 3\" Hardwood", table_cell_center),
            Paragraph("1-1/8\" &times; 2-1/2\" &times; 28\"", table_cell_center),
            Paragraph("Ash / Oak / Maple", table_cell_style),
            Paragraph("Clamp paired &amp; drill 9/16\" holes: base pivot at 19\" from bottom; 4 capacity holes spaced 1-1/8\" at top.", table_cell_style)
        ],
        [
            Paragraph("<b>[C]</b>", table_cell_center),
            Paragraph("V-Groove Clamp Head", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("3&times;4 Hardwood Block", table_cell_center),
            Paragraph("2-1/2\" &times; 3-1/2\" &times; 7\"", table_cell_center),
            Paragraph("Hard Maple / Oak", table_cell_style),
            Paragraph("Mill 90&deg; V-groove (3/4\" deep) down centerline on 7\" bottom face. Contact-cement 5 oz tooling leather.", table_cell_style)
        ],
        [
            Paragraph("<b>[D]</b>", table_cell_center),
            Paragraph("Foot Treadle Bar", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("2&times;3 Hardwood", table_cell_center),
            Paragraph("1-1/2\" &times; 2\" &times; 9\"", table_cell_center),
            Paragraph("Ash / Oak", table_cell_style),
            Paragraph("Cross-screwed to arm bottoms with two 5/16\" &times; 3-1/2\" timber screws per side. Heavy 3/8\" edge roundovers.", table_cell_style)
        ],
        [
            Paragraph("<b>[E]</b>", table_cell_center),
            Paragraph("Adjustable Work Ramp", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("2&times;6 or 6/4 Hardwood", table_cell_center),
            Paragraph("1-1/2\" &times; 5\" &times; 16\"", table_cell_center),
            Paragraph("Ash / Maple / Pine", table_cell_style),
            Paragraph("Front bevel 15&deg; for drawknife clearance. Rear end rests on cleat [F] or pins through bed ears.", table_cell_style)
        ],
        [
            Paragraph("<b>[F]</b>", table_cell_center),
            Paragraph("Ramp Incline Cleat", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("2&times;2 Offcut", table_cell_center),
            Paragraph("1-1/2\" &times; 1-1/2\" &times; 5\"", table_cell_center),
            Paragraph("Any Hardwood", table_cell_style),
            Paragraph("Fastened across bed at 10\" mark with glue and two #9 &times; 2-1/2\" screws. Proves rock-solid 14&deg; ramp incline.", table_cell_style)
        ],
        [
            Paragraph("<b>[G]</b>", table_cell_center),
            Paragraph("Under-Seat Bench Stop", table_cell_style),
            Paragraph("1", table_cell_center),
            Paragraph("2&times;2 Offcut", table_cell_center),
            Paragraph("1-1/2\" &times; 2\" &times; 7\"", table_cell_center),
            Paragraph("Any Hardwood", table_cell_style),
            Paragraph("Glued &amp; screwed across underside of bed 20\" from front. Hooks over chair rim to eliminate sliding.", table_cell_style)
        ]
    ]

    cut_table = Table(cutlist_data, colWidths=[24, 98, 20, 85, 95, 72, 110])
    cut_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TIMBER_BROWN),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, TABLE_GRID),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, TABLE_ALT_BG]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(cut_table)
    story.append(Spacer(1, 4))

    # Board Cutting Diagram & Hole Schedule Drawing
    dwg4 = Drawing(504, 180)
    dwg4.add(Rect(0, 0, 504, 180, rx=4, ry=4, fillColor=colors.Color(0.988, 0.985, 0.975), strokeColor=TABLE_GRID, strokeWidth=0.5))

    dwg4.add(String(14, 168, "FIGURE 4.1: LUMBER BOARD CUTTING LAYOUT & CRITICAL HOLE COORDINATES", fontName='Helvetica-Bold', fontSize=8.0, fillColor=TIMBER_BROWN))

    # Board 1: 8-ft 2x8 (or 6/4 x 8" Ash, 8 ft long)
    dwg4.add(Rect(14, 105, 475, 45, rx=2, ry=2, fillColor=WHITE, strokeColor=DARK_CHARCOAL, strokeWidth=0.7))
    dwg4.add(String(20, 140, "BOARD 1: 6/4 Hardwood or 2x8 (8 ft / 96\" Stock)", fontName='Helvetica-Bold', fontSize=6.8, fillColor=DARK_CHARCOAL))

    # Part A: Bed (36" = 175 pt)
    dwg4.add(Rect(18, 110, 175, 25, fillColor=WOOD_TOP, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg4.add(String(105, 120, "Part [A]: Main Bed (1-1/2\" x 7\" x 36\")", fontName='Helvetica-Bold', fontSize=6.2, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    # Kerf
    dwg4.add(Line(194, 110, 194, 135, strokeColor=ACCENT_ORANGE, strokeWidth=0.8, strokeDashArray=[2, 1]))

    # Part E: Work Ramp (16" = 78 pt)
    dwg4.add(Rect(196, 110, 78, 25, fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg4.add(String(235, 120, "Part [E]: Ramp (16\")", fontName='Helvetica-Bold', fontSize=5.8, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    dwg4.add(Line(275, 110, 275, 135, strokeColor=ACCENT_ORANGE, strokeWidth=0.8, strokeDashArray=[2, 1]))

    # Twin Stirrup Arms [B1, B2] ripped from stock (each 28" = 136 pt, 2-1/2" wide)
    dwg4.add(Rect(277, 123, 136, 12, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg4.add(String(345, 126, "Part [B1]: Stirrup Arm 1 (28\")", fontName='Helvetica', fontSize=5.5, fillColor=WHITE, textAnchor='middle'))
    dwg4.add(Rect(277, 110, 136, 12, fillColor=WOOD_SIDE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg4.add(String(345, 113, "Part [B2]: Stirrup Arm 2 (28\")", fontName='Helvetica', fontSize=5.5, fillColor=WHITE, textAnchor='middle'))
    dwg4.add(Line(414, 110, 414, 135, strokeColor=ACCENT_ORANGE, strokeWidth=0.8, strokeDashArray=[2, 1]))

    # Offcuts: [C], [D], [F], [G]
    dwg4.add(Rect(416, 110, 34, 25, fillColor=JAW_ACCENT, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg4.add(String(433, 120, "[C] Jaw", fontName='Helvetica-Bold', fontSize=5.5, fillColor=WHITE, textAnchor='middle'))
    dwg4.add(Rect(452, 110, 32, 25, fillColor=CALLOUT_BG, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg4.add(String(468, 123, "[D] Treadle", fontName='Helvetica', fontSize=5.0, fillColor=TIMBER_BROWN, textAnchor='middle'))
    dwg4.add(String(468, 114, "[F],[G] Cleats", fontName='Helvetica', fontSize=5.0, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # Hole Schedule Diagram (Bottom Left)
    dwg4.add(Rect(14, 12, 240, 85, rx=2, ry=2, fillColor=WHITE, strokeColor=TABLE_GRID, strokeWidth=0.5))
    dwg4.add(String(20, 85, "STIRRUP ARM [B] HOLE COORDINATES", fontName='Helvetica-Bold', fontSize=6.8, fillColor=DARK_CHARCOAL))
    
    # Arm graphic horizontal
    dwg4.add(Rect(24, 45, 220, 16, fillColor=WOOD_FRONT, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    # Holes
    dwg4.add(Circle(150, 53, 2.5, fillColor=WHITE, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    dwg4.add(String(150, 64, "Pivot [1]", fontName='Helvetica-Bold', fontSize=5.5, fillColor=TIMBER_BROWN, textAnchor='middle'))
    dwg4.add(String(150, 36, "19\" from foot", fontName='Helvetica', fontSize=5.2, fillColor=MEDIUM_GREY, textAnchor='middle'))

    for hx, lbl in [(215, "1"), (223, "2"), (231, "3"), (239, "4")]:
        dwg4.add(Circle(hx, 53, 1.8, fillColor=WHITE, strokeColor=DARK_CHARCOAL, strokeWidth=0.5))
    dwg4.add(String(227, 64, "4 Capacity Holes", fontName='Helvetica-Bold', fontSize=5.5, fillColor=TIMBER_BROWN, textAnchor='middle'))
    dwg4.add(String(227, 36, "1-1/8\" Spacing", fontName='Helvetica', fontSize=5.2, fillColor=MEDIUM_GREY, textAnchor='middle'))

    dwg4.add(String(20, 20, "* CRITICAL: Clamp both arms face-to-face; bore 9/16\" holes in one pass.", fontName='Helvetica-Bold', fontSize=5.8, fillColor=ACCENT_ORANGE))

    # Hardware & Consumables Schedule (Bottom Right)
    dwg4.add(Rect(260, 12, 229, 85, rx=2, ry=2, fillColor=WHITE, strokeColor=TABLE_GRID, strokeWidth=0.5))
    dwg4.add(String(266, 85, "HARDWARE & CONSUMABLES SCHEDULE", fontName='Helvetica-Bold', fontSize=6.8, fillColor=DARK_CHARCOAL))

    hw_items = [
        "- [1] Main Pivot Pin: 1/2\"-13 x 8\" Grade 5 Hex Bolt or Hitch Pin",
        "- [2] Capacity Pin: 1/2\" x 8\" Quick-Release Wire Lock Pin / Bolt",
        "- Washers: 4 x 1/2\" Zinc-Plated Heavy Fender Washers (1-1/2\" OD)",
        "- Nuts: 2 x 1/2\"-13 Wing Nuts or Steel Thumb Knobs",
        "- Structural Screws: 12 x #9 x 2-1/2\" Star-Drive Wood Screws",
        "- Tooling Leather: 5 oz Veg-Tanned Leather strip (2-1/2\" x 7\")",
        "- Adhesive & Finish: Contact Cement + Boiled Linseed Oil"
    ]
    y_hw = 72
    for hwi in hw_items:
        dwg4.add(String(266, y_hw, hwi, fontName='Helvetica', fontSize=5.8, fillColor=DARK_CHARCOAL))
        y_hw -= 8.5

    story.append(dwg4)

    # ==================================================================
    # PAGE 5: STEP-BY-STEP BUILD SEQUENCE & TUNING GUIDE
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("PACK-FLAT SHAVE PONY &mdash; step-by-step build &amp; tuning", page_header_style))
    
    hr5 = Drawing(504, 3)
    draw_header_rule(hr5, y=1, width=504)
    story.append(hr5)
    story.append(Spacer(1, 4))

    story.append(Paragraph("Complete 12-Step Shop Build Sequence", section_heading_style))

    steps = [
        "<b>1. Mill and select stock:</b> Plane your stock flat, true, and square to 1-1/2\" thickness for the bed, ramp, and cleats, and 1-1/8\" for the twin swing arms. Straight, quartersawn or rift grain is best for the arms to withstand high tensile pull.",
        "<b>2. Shape the main seat bed plank [A]:</b> Cut the bed to 36\" long by 7\" wide. On the carver half (from the 16\" mark back to 36\"), mark a gentle taper along both sides inward to 5-1/2\" at the waist for leg comfort, then taper back out to 7\" at the seat. Ease all top edges with a 3/8\" roundover bit or hand plane.",
        "<b>3. Pair-drill the twin stirrup arms [B]:</b> Cut both swing arms to exactly 28\" long and 2-1/2\" wide. Clamp them face-to-face with precision. Bore the 9/16\" main pivot hole through both simultaneously on the drill press at 19\" from the bottom end. At the top end, bore the 4 paired capacity holes spaced 1-1/8\" on center.",
        "<b>4. Drill main bed pivot hole:</b> Mark the bed edge 8\" back from the front end and 3/4\" up from the bottom face. Bore a 9/16\" hole perpendicular to the face on the drill press. Test-fit the 1/2\" pivot bolt [1] to ensure free, silky swing without slop.",
        "<b>5. Mill the 90&deg; V-groove clamp jaw [C]:</b> Cut a 2-1/2\" &times; 3-1/2\" &times; 7\" hardwood block. Scribe the centerline along the 7\" length on the 3-1/2\" bottom face. Set your table saw blade to 45&deg; and cut a 90&deg; V-notch 3/4\" deep into the face. Smooth with a cabinet rasp.",
        "<b>6. Line jaw with tooling leather:</b> Cut a strip of 4&ndash;6 oz vegetable-tanned leather to fit the V-groove and flat shoulders. Apply contact cement to both the wood and the leather back. When tacky, burnish into place rough side out for maximum non-slip grip.",
        "<b>7. Assemble the stirrup frame [B, C, D]:</b> Fasten the clamp head [C] across the upper ends of the twin arms with glue and counter-bored 5/16\" &times; 3-1/2\" structural screws. Screw the 1-1/2\" &times; 2\" &times; 9\" foot treadle bar [D] across the bottom ends, ensuring exactly 7-1/8\" clear clearance between arms.",
        "<b>8. Machine the work ramp [E]:</b> Cut the ramp to 16\" long by 5\" wide. Bevel the front nose 15&deg; downward for drawknife tool clearance. Round the rear carver end. Check that it fits smoothly between the twin arms when assembled.",
        "<b>9. Install ramp cleat [F] and chair stop [G]:</b> Glue and screw the 1-1/2\" square incline cleat [F] across the bed at the 10\" mark. Fasten the under-seat bench stop [G] across the bed underside at the 20\" mark using four 2-1/2\" timber screws.",
        "<b>10. Dry-fit and kinematic verification:</b> Slide the stirrup frame over the bed, insert the 1/2\" &times; 8\" pivot pin [1] with fender washers, and install the wing nut. Slide a scrap spindle under the jaw and push with your foot. Verify that a light 15 lb foot tap locks the spindle immovably.",
        "<b>11. Pack-flat test:</b> Release the upper jaw pin, swing the stirrup collinear with the bed, and verify that the whole unit collapses into a 3-1/2\" thick flat package.",
        "<b>12. Finish and wax:</b> Disassemble, sand all surfaces to 180-grit, soften every sharp edge, and apply two coats of boiled linseed oil or Danish oil. Apply paraffin or paste wax to the wooden pivot contact zones for smooth, squeak-free operation."
    ]

    for step in steps:
        story.append(Paragraph(step, bullet_style))

    story.append(Spacer(1, 4))
    story.append(Paragraph("Tuning, Maintenance &amp; Safe Drawknife Practice", section_heading_style))

    tips = [
        "&bull; <b>Leather care &amp; rosin:</b> If the leather jaw lining becomes burnished or slick after heavy use, scuff it lightly with 80-grit sandpaper. Dusting with powdered violin rosin gives an extraordinary, non-marring bite on green hardwood.",
        "&bull; <b>Treadle height adjustment:</b> If you carve from a tall drafting chair or a low stump, simply reposition the foot treadle [D] up or down by 1\" using alternate pre-drilled screw holes in the arm bottoms.",
        "&bull; <b>Safe drawknife body mechanics:</b> Never pull using only your wrists or biceps. Keep your wrists locked straight, elbows tucked tightly into your ribs, and pull using your back lats and abdominal core while bracing with your foot.",
        "&bull; <b>Emergency safety stop:</b> Maintain a clean 2\" unworked margin at the near end of your workpiece to prevent the drawknife blade from ever coming near your fingers or thighs."
    ]

    for tip in tips:
        story.append(Paragraph(tip, bullet_style))

    doc.build(story)
    print(f"SUCCESS: Generated {filename}")

if __name__ == '__main__':
    out_pdf = r"C:\Users\v-mariorivas\Downloads\pack-flat-shave-pony-plans.pdf"
    build_pdf(out_pdf)
