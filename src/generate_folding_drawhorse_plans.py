"""
generate_folding_drawhorse_plans.py
Generates a complete, professional 5-page shop plan PDF for the Folding Drawhorse / Shave Pony,
reconstructed from Video-16373.mp4 and styled exactly like the user's reference plans
(knockdown-slab-stool-plans.pdf, flip-top-cart-build-sheet.pdf, hersted-portable-shave-horse.pdf).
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
# COLOR PALETTE (Exact match to reference plans)
# ----------------------------------------------------------------------
DARK_CHARCOAL  = colors.Color(0.114, 0.114, 0.114)  # #1D1D1D
MEDIUM_GREY    = colors.Color(0.420, 0.420, 0.420)  # #6B6B6B
TIMBER_BROWN   = colors.Color(0.541, 0.353, 0.169)  # #8A5A2B
CALLOUT_BG     = colors.Color(0.984, 0.953, 0.894)  # #FBF3E4
CALLOUT_STROKE = colors.Color(0.541, 0.353, 0.169)  # #8A5A2B
TABLE_ALT_BG   = colors.Color(0.965, 0.949, 0.918)  # #F6F2EA
TABLE_GRID     = colors.Color(0.812, 0.776, 0.714)  # #CFC6B6
WOOD_FILL      = colors.Color(0.906, 0.827, 0.682)  # #E7D3AE
WOOD_CLEAT     = colors.Color(0.831, 0.725, 0.557)  # #D4B98E
JAW_ACCENT     = colors.Color(0.541, 0.353, 0.169)  # #8A5A2B
METAL_FILL     = colors.Color(0.627, 0.647, 0.667)  # #A0A5AA
CHAIR_LINE     = colors.Color(0.650, 0.650, 0.650)  # Light grey
DIM_LINE_COL   = colors.Color(0.420, 0.420, 0.420)  # #6B6B6B

# ----------------------------------------------------------------------
# DRAWING HELPERS
# ----------------------------------------------------------------------
def draw_dim_line(dwg, x1, y1, x2, y2, text, offset=12, is_vert=False):
    """Draws an architectural dimension line with end ticks, witness lines, and text."""
    if is_vert:
        x = x1 + offset
        dwg.add(Line(x, y1, x, y2, strokeColor=DIM_LINE_COL, strokeWidth=0.5))
        dwg.add(Line(x - 3, y1, x + 3, y1, strokeColor=DIM_LINE_COL, strokeWidth=0.5))
        dwg.add(Line(x - 3, y2, x + 3, y2, strokeColor=DIM_LINE_COL, strokeWidth=0.5))
        if abs(offset) > 3:
            dwg.add(Line(x1, y1, x + (2 if offset > 0 else -2), y1, strokeColor=DIM_LINE_COL, strokeWidth=0.4, strokeDashArray=[2, 2]))
            dwg.add(Line(x2, y2, x + (2 if offset > 0 else -2), y2, strokeColor=DIM_LINE_COL, strokeWidth=0.4, strokeDashArray=[2, 2]))
        ymid = (y1 + y2) / 2
        dwg.add(String(x + (4 if offset > 0 else -4), ymid - 2.5, text, fontName='Helvetica', fontSize=7.0, fillColor=DARK_CHARCOAL, textAnchor='start' if offset > 0 else 'end'))
    else:
        y = y1 + offset
        dwg.add(Line(x1, y, x2, y, strokeColor=DIM_LINE_COL, strokeWidth=0.5))
        dwg.add(Line(x1, y - 3, x1, y + 3, strokeColor=DIM_LINE_COL, strokeWidth=0.5))
        dwg.add(Line(x2, y - 3, x2, y + 3, strokeColor=DIM_LINE_COL, strokeWidth=0.5))
        if abs(offset) > 3:
            dwg.add(Line(x1, y1, x1, y + (2 if offset > 0 else -2), strokeColor=DIM_LINE_COL, strokeWidth=0.4, strokeDashArray=[2, 2]))
            dwg.add(Line(x2, y2, x2, y + (2 if offset > 0 else -2), strokeColor=DIM_LINE_COL, strokeWidth=0.4, strokeDashArray=[2, 2]))
        xmid = (x1 + x2) / 2
        dwg.add(String(xmid, y + (3.5 if offset > 0 else -8.5), text, fontName='Helvetica', fontSize=7.0, fillColor=DARK_CHARCOAL, textAnchor='middle'))

def draw_header_rule(dwg, y=0, width=504):
    """Draws the crisp warm brown rule under page headers."""
    dwg.add(Line(0, y, width, y, strokeColor=TIMBER_BROWN, strokeWidth=1.1))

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

    # Custom typography styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=21,
        textColor=DARK_CHARCOAL,
        spaceAfter=2
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.2,
        leading=11.5,
        textColor=MEDIUM_GREY,
        spaceAfter=5
    )

    page_header_style = ParagraphStyle(
        'PageHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13.5,
        leading=16.5,
        textColor=DARK_CHARCOAL,
        spaceAfter=3
    )

    section_heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=13.5,
        textColor=TIMBER_BROWN,
        spaceBefore=5,
        spaceAfter=3
    )

    bullet_style = ParagraphStyle(
        'BulletDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.4,
        leading=11.0,
        textColor=DARK_CHARCOAL,
        leftIndent=11,
        firstLineIndent=-7,
        spaceAfter=1.8
    )

    callout_style = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.3,
        leading=10.8,
        textColor=DARK_CHARCOAL
    )

    caption_style = ParagraphStyle(
        'Caption',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.8,
        leading=10.0,
        textColor=MEDIUM_GREY,
        spaceBefore=2
    )

    th_style = ParagraphStyle(
        'TH',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.8,
        leading=9.5,
        textColor=colors.white
    )

    td_style = ParagraphStyle(
        'TD',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.6,
        leading=9.5,
        textColor=DARK_CHARCOAL
    )

    td_bold = ParagraphStyle(
        'TDBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.6,
        leading=9.5,
        textColor=DARK_CHARCOAL
    )

    def p_cell(text, is_bold=False):
        return Paragraph(str(text), td_bold if is_bold else td_style)

    def th_cell(text):
        return Paragraph(str(text), th_style)

    story = []

    # ==================================================================
    # PAGE 1: TITLE, SOURCE NOTE, OVERALL DIMS, CUT LIST
    # ==================================================================
    story.append(Paragraph("Folding Drawhorse", title_style))
    story.append(Paragraph("Compact shave pony for use with standard chair &nbsp;|&nbsp; Self-wedging clamp jaw, 2-second folding action", subtitle_style))
    
    hr_dwg = Drawing(504, 3)
    draw_header_rule(hr_dwg, y=1, width=504)
    story.append(hr_dwg)
    story.append(Spacer(1, 4))

    callout_html = (
        "<b>Note on the source &amp; kinematics.</b> Reverse-engineered from <i>Video-16373.mp4</i> "
        "(a 44-second demonstration of rapid deployment, drawknifing, and instant teardown). "
        "Unlike traditional 6-foot floor shave horses that require straddling a dedicated trestle bench with "
        "treadle swing arms, this hybrid design pairs with any standard shop chair or stool. "
        "The sloped ramp cantilevers back between the operator's knees, propped by a diagonal strut. "
        "Crucially, clamping is <b>entirely self-wedging</b>: the drawknife stroke pulls the timber rearward, "
        "automatically wedging it against the angled pivot jaw. The harder the cut, the tighter it bites—no foot pedal pumping required."
    )
    callout_p = Paragraph(callout_html, callout_style)
    callout_table = Table([[callout_p]], colWidths=[504])
    callout_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), CALLOUT_BG),
        ('BOX', (0,0), (-1,-1), 0.8, CALLOUT_STROKE),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(callout_table)
    story.append(Spacer(1, 4))

    story.append(Paragraph("What the video shows vs. what is engineered", section_heading_style))
    story.append(Paragraph("&bull; <b>Twin upright tower:</b> Two tall timber legs spaced to capture the work table, capped with a sturdy carry handle.", bullet_style))
    story.append(Paragraph("&bull; <b>Pivoting work ramp:</b> Hinges on a through-bolt near the top, swinging 90&deg; from an inclined rest down into vertical nesting.", bullet_style))
    story.append(Paragraph("&bull; <b>Diagonal prop strut:</b> Pivots from the bottom runner and birdsmouth-wedges into a solid stop cleat under the ramp.", bullet_style))
    story.append(Paragraph("&bull; <b>Folding base runners:</b> Two floor runners extend rearward beneath the carver's chair, anchoring the tower and folding flat for storage.", bullet_style))
    story.append(Paragraph("&bull; <b>Self-wedging cam jaw:</b> Leather-lined jaw block bites stock from 1/4\" to 2-1/2\" thick on the pull stroke, releasing freely on push.", bullet_style))
    story.append(Spacer(1, 4))

    story.append(Paragraph("Overall dimensions", section_heading_style))
    dim_data = [
        [th_cell("Configuration"), th_cell("Imperial"), th_cell("Metric"), th_cell("Notes")],
        [p_cell("Working footprint (deployed)", True), p_cell("28\" L &times; 10\" W &times; 34\" H"), p_cell("710 &times; 254 &times; 864 mm"), p_cell("Tower vertical, base runners flat on floor")],
        [p_cell("Storage footprint (folded)", True), p_cell("8\" D &times; 10\" W &times; 36\" H"), p_cell("203 &times; 254 &times; 914 mm"), p_cell("Nests flat; carries briefcase-style by top handle")],
        [p_cell("Work ramp height & tilt", True), p_cell("20\" to 22\" at jaw, 14&deg; incline"), p_cell("510 to 560 mm, 14&deg; slope"), p_cell("Ergonomic alignment with 17\"-18\" standard chairs")],
        [p_cell("Work table width", True), p_cell("5-1/2\" front, tapers to 4-1/2\""), p_cell("140 mm front, tapers to 114 mm"), p_cell("Provides comfortable leg clearance while seated")],
        [p_cell("Weight (nominal pine build)", True), p_cell("Approx. 16.5 lbs (7.5 kg)"), p_cell("Hardwood build: ~24 lbs"), p_cell("Balanced carrying center of gravity")]
    ]
    dim_table = Table(dim_data, colWidths=[130, 115, 115, 144])
    dim_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), TIMBER_BROWN),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, TABLE_ALT_BG]),
        ('GRID', (0,0), (-1,-1), 0.4, TABLE_GRID),
        ('TOPPADDING', (0,0), (-1,-1), 2.2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.2),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(dim_table)
    story.append(Spacer(1, 5))

    story.append(Paragraph("Cut list &mdash; 2x stock &amp; hardwood", section_heading_style))
    cut_data = [
        [th_cell("#"), th_cell("Part"), th_cell("Qty"), th_cell("Stock Size"), th_cell("Finished Size (in)"), th_cell("Material"), th_cell("Machining / Joinery Notes")],
        [p_cell("1"), p_cell("Upright Leg", True), p_cell("2"), p_cell("2 &times; 6 &times; 36\""), p_cell("1-1/2 &times; 5-1/2 &times; 34\""), p_cell("Pine / Ash"), p_cell("1/2\" pivot hole at 3\" from top; bottom hinge hole")],
        [p_cell("2"), p_cell("Work Table / Ramp", True), p_cell("1"), p_cell("2 &times; 6 &times; 30\""), p_cell("1-1/2 &times; 5-1/2 &times; 28\""), p_cell("Pine / Ash"), p_cell("Tapered to 4-1/2\" rear; 1/2\" pivot; stop cleat under")],
        [p_cell("3"), p_cell("Diagonal Prop Strut", True), p_cell("1"), p_cell("2 &times; 4 &times; 26\""), p_cell("1-1/2 &times; 3-1/2 &times; 24\""), p_cell("Pine / Ash"), p_cell("45&deg; birdsmouth notch at top; 3/8\" base pivot hole")],
        [p_cell("4"), p_cell("Base Floor Runner", True), p_cell("2"), p_cell("2 &times; 4 &times; 28\""), p_cell("1-1/2 &times; 3-1/2 &times; 26\""), p_cell("Pine / Ash"), p_cell("Hinges to uprights; cross-pin hole for prop strut")],
        [p_cell("5"), p_cell("Base Cross-Foot", True), p_cell("2"), p_cell("2 &times; 4 &times; 10\""), p_cell("1-1/2 &times; 3-1/2 &times; 8-1/2\""), p_cell("Pine / Ash"), p_cell("Ties runners at front and rear; floor grip pads")],
        [p_cell("6"), p_cell("Ramp Stop Cleat", True), p_cell("1"), p_cell("2 &times; 4 offcut"), p_cell("1-1/2 &times; 2-1/2 &times; 5-1/2\""), p_cell("Hardwood"), p_cell("Glued & screwed to table underside at 11\" setback")],
        [p_cell("7"), p_cell("Self-Wedging Jaw", True), p_cell("1"), p_cell("Hardwood block"), p_cell("2-1/2 &times; 3-1/2 &times; 5-1/2\""), p_cell("Oak / Maple"), p_cell("15&deg; wedge cam profile; leather gripping pad")],
        [p_cell("8"), p_cell("Top Carry Handle", True), p_cell("1"), p_cell("Hardwood dowel"), p_cell("1-1/4\" dia. &times; 8-1/2\""), p_cell("Oak / Ash"), p_cell("Spans upright tops; serves as carrying grip")]
    ]
    cut_table = Table(cut_data, colWidths=[16, 92, 22, 68, 98, 58, 150])
    cut_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), TIMBER_BROWN),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, TABLE_ALT_BG]),
        ('GRID', (0,0), (-1,-1), 0.4, TABLE_GRID),
        ('TOPPADDING', (0,0), (-1,-1), 2.2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.2),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(cut_table)
    story.append(Spacer(1, 4))
    story.append(Paragraph("Lumber estimate: One standard 8-foot 2&times;6 and two 8-foot 2&times;4s provide all structural components with ample offcuts for cleats and feet.", caption_style))

    # ==================================================================
    # PAGE 2: COMPONENT DETAILS & MARKING OUT (VECTOR DRAWINGS)
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("Folding Drawhorse &mdash; parts &amp; marking out", page_header_style))
    
    hr2 = Drawing(504, 3)
    draw_header_rule(hr2, y=1, width=504)
    story.append(hr2)
    story.append(Spacer(1, 4))

    d2 = Drawing(504, 650)

    # 1. UPRIGHT LEG (Part 1)
    u_x, u_y, u_w, u_h = 55, 365, 42, 255
    d2.add(Rect(u_x, u_y, u_w, u_h, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Line(u_x, u_y + u_h - 6, u_x + 6, u_y + u_h, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Circle(u_x + u_w/2, u_y + u_h - 8, 4.5, fillColor=colors.white, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d2.add(Circle(u_x + u_w/2, u_y + u_h - 22.5, 3.5, fillColor=colors.white, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d2.add(Circle(u_x + u_w/2, u_y + 15, 3.0, fillColor=colors.white, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))

    d2.add(String(u_x + u_w/2, u_y + 140, "UPRIGHT", fontName='Helvetica-Bold', fontSize=7.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    d2.add(String(u_x + u_w/2, u_y + 128, "LEG (2)", fontName='Helvetica-Bold', fontSize=7.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    d2.add(String(u_x + u_w/2, u_y + 114, "1-1/2\" x 5-1/2\"", fontName='Helvetica', fontSize=6.5, fillColor=MEDIUM_GREY, textAnchor='middle'))
    d2.add(String(u_x + u_w/2, u_y + 104, "x 34\"", fontName='Helvetica', fontSize=6.5, fillColor=MEDIUM_GREY, textAnchor='middle'))
    draw_dim_line(d2, u_x, u_y + u_h, u_x + u_w, u_y + u_h, "5-1/2\"", offset=12)
    draw_dim_line(d2, u_x, u_y, u_x, u_y + u_h, "34\" overall", offset=-18, is_vert=True)
    draw_dim_line(d2, u_x + u_w, u_y + u_h - 22.5, u_x + u_w, u_y + u_h, "3\" pivot", offset=15, is_vert=True)
    draw_dim_line(d2, u_x + u_w, u_y, u_x + u_w, u_y + 15, "2\" hinge", offset=15, is_vert=True)

    # 2. WORK TABLE / RAMP (Part 2) - Plan & Elevation
    rt_x, rt_y = 140, 520
    rt_l = 195
    rt_w_front = 41
    rt_w_rear = 34
    ramp_pts = [
        rt_x, rt_y,
        rt_x + rt_l, rt_y + (rt_w_front - rt_w_rear)/2,
        rt_x + rt_l, rt_y + rt_w_front - (rt_w_front - rt_w_rear)/2,
        rt_x, rt_y + rt_w_front
    ]
    d2.add(Polygon(ramp_pts, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Circle(rt_x + 11, rt_y + rt_w_front/2, 3.5, fillColor=colors.white, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    cleat_dist = 11 * 7.5
    cleat_len = 2.5 * 7.5
    d2.add(Rect(rt_x + cleat_dist, rt_y + 2, cleat_len, rt_w_front - 6, fillColor=None, strokeColor=TIMBER_BROWN, strokeWidth=0.8, strokeDashArray=[2,2]))

    d2.add(String(rt_x + rt_l/2, rt_y + 22, "WORK TABLE / RAMP (1) — PLAN VIEW", fontName='Helvetica-Bold', fontSize=8, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    d2.add(String(rt_x + rt_l/2, rt_y + 10, "28\" long | 5-1/2\" front tapering to 4-1/2\" rear for leg room", fontName='Helvetica', fontSize=6.8, fillColor=MEDIUM_GREY, textAnchor='middle'))
    draw_dim_line(d2, rt_x, rt_y + rt_w_front, rt_x + rt_l, rt_y + rt_w_front, "28\" length", offset=14)
    draw_dim_line(d2, rt_x, rt_y, rt_x, rt_y + rt_w_front, "5-1/2\"", offset=-14, is_vert=True)
    draw_dim_line(d2, rt_x + rt_l, rt_y + 3.5, rt_x + rt_l, rt_y + 37.5, "4-1/2\"", offset=10, is_vert=True)

    # Work Table Side Elevation
    re_y = 445
    re_th = 1.5 * 7.5
    d2.add(Rect(rt_x, re_y, rt_l, re_th, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    cleat_h = 1.5 * 7.5
    d2.add(Rect(rt_x + cleat_dist, re_y - cleat_h, cleat_len, cleat_h, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Circle(rt_x + 11, re_y + re_th/2, 3.5, fillColor=colors.white, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d2.add(String(rt_x + cleat_dist + cleat_len/2, re_y - cleat_h - 12, "STOP CLEAT (1-1/2\" x 2-1/2\")", fontName='Helvetica', fontSize=6.5, fillColor=TIMBER_BROWN, textAnchor='middle'))
    draw_dim_line(d2, rt_x, re_y, rt_x + 11, re_y, "1-1/2\"", offset=-24)
    draw_dim_line(d2, rt_x + 11, re_y, rt_x + cleat_dist, re_y, "11\" to cleat", offset=-24)
    draw_dim_line(d2, rt_x, re_y, rt_x, re_y + re_th, "1-1/2\"", offset=-14, is_vert=True)

    # FRONT ELEVATION / TOWER SPACING DETAIL (Right side of Page 2)
    tw_x = 395
    tw_y = 365
    tw_leg_w = 12
    tw_pocket = 42 # 5-5/8" pocket
    tw_h = 255
    d2.add(Rect(tw_x, tw_y, tw_leg_w, tw_h, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Rect(tw_x + tw_leg_w + tw_pocket, tw_y, tw_leg_w, tw_h, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Rect(tw_x - 3, tw_y + tw_h - 12, tw_leg_w*2 + tw_pocket + 6, 8, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Line(tw_x - 6, tw_y + tw_h - 22.5, tw_x + tw_leg_w*2 + tw_pocket + 6, tw_y + tw_h - 22.5, strokeColor=METAL_FILL, strokeWidth=2.0))
    d2.add(Rect(tw_x + tw_leg_w + 1, tw_y + 20, tw_pocket - 2, 210, fillColor=None, strokeColor=TIMBER_BROWN, strokeWidth=0.8, strokeDashArray=[2,2]))

    d2.add(String(tw_x + (tw_leg_w*2 + tw_pocket)/2, tw_y + tw_h + 10, "TOWER FRONT VIEW", fontName='Helvetica-Bold', fontSize=7.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    d2.add(String(tw_x + (tw_leg_w*2 + tw_pocket)/2, tw_y + 120, "5-5/8\" POCKET", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN, textAnchor='middle'))
    d2.add(String(tw_x + (tw_leg_w*2 + tw_pocket)/2, tw_y + 108, "for ramp swing", fontName='Helvetica', fontSize=6.0, fillColor=MEDIUM_GREY, textAnchor='middle'))
    draw_dim_line(d2, tw_x + tw_leg_w, tw_y + tw_h - 40, tw_x + tw_leg_w + tw_pocket, tw_y + tw_h - 40, "5-5/8\" pocket", offset=0)
    draw_dim_line(d2, tw_x, tw_y, tw_x + tw_leg_w*2 + tw_pocket, tw_y, "8-5/8\" overall", offset=-18)

    # 3. DIAGONAL PROP STRUT (Part 3)
    p_x, p_y = 150, 325
    p_l = 180
    p_w = 26
    notch_pts = [
        p_x, p_y,
        p_x + p_l - 18, p_y,
        p_x + p_l, p_y + p_w/2,
        p_x + p_l - 14, p_y + p_w,
        p_x, p_y + p_w
    ]
    d2.add(Polygon(notch_pts, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Circle(p_x + 11, p_y + p_w/2, 3.0, fillColor=colors.white, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d2.add(String(p_x + p_l/2 + 10, p_y + 9, "DIAGONAL PROP STRUT (1) — 1-1/2\" x 3-1/2\" x 24\"", fontName='Helvetica-Bold', fontSize=7.2, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    draw_dim_line(d2, p_x, p_y + p_w, p_x + p_l, p_y + p_w, "24\" overall", offset=12)
    draw_dim_line(d2, p_x, p_y, p_x, p_y + p_w, "3-1/2\"", offset=-18, is_vert=True)
    d2.add(String(p_x + p_l - 8, p_y - 12, "45° birdsmouth notch", fontName='Helvetica', fontSize=6.5, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # 4. BASE FLOOR RUNNER (Part 4)
    b_x, b_y = 150, 215
    b_l = 195
    b_w = 26
    d2.add(Rect(b_x, b_y, b_l, b_w, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Circle(b_x + 15, b_y + b_w/2, 3.0, fillColor=colors.white, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d2.add(Circle(b_x + 45, b_y + b_w/2, 3.0, fillColor=colors.white, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d2.add(Rect(b_x + 2, b_y - 4, 30, 4, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d2.add(Rect(b_x + b_l - 32, b_y - 4, 30, 4, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))

    d2.add(String(b_x + 125, b_y + 9, "BASE FLOOR RUNNER (2) — 1-1/2\" x 3-1/2\" x 26\"", fontName='Helvetica-Bold', fontSize=7.2, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    draw_dim_line(d2, b_x, b_y + b_w, b_x + b_l, b_y + b_w, "26\" length", offset=12)
    draw_dim_line(d2, b_x, b_y, b_x + 15, b_y, "2\" hinge", offset=-14)
    draw_dim_line(d2, b_x + 15, b_y, b_x + 45, b_y, "4\" to prop pin", offset=-26)

    # 5. SELF-WEDGING CAM JAW & CLAMP HEAD (Part 7)
    j_x, j_y = 55, 45
    j_w, j_h = 100, 75
    jaw_pts = [
        j_x, j_y + 12,
        j_x + j_w, j_y + 35,
        j_x + j_w, j_y + j_h,
        j_x, j_y + j_h
    ]
    d2.add(Polygon(jaw_pts, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(Line(j_x, j_y + 10, j_x + j_w, j_y + 33, strokeColor=TIMBER_BROWN, strokeWidth=2.5))
    d2.add(Circle(j_x + 25, j_y + j_h - 18, 3.5, fillColor=colors.white, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d2.add(String(j_x + j_w/2, j_y + j_h + 8, "SELF-WEDGING JAW BLOCK", fontName='Helvetica-Bold', fontSize=8, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    d2.add(String(j_x + j_w/2, j_y + 48, "2-1/2\" x 3-1/2\" x 5-1/2\" Hardwood", fontName='Helvetica', fontSize=6.8, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    d2.add(String(j_x + j_w/2, j_y - 4, "15° wedge ramp + 4-6 oz leather pad", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # 6. BASE CROSS-FOOT & TOP HANDLE (Parts 5 & 8)
    d2.add(Rect(220, 80, 130, 26, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(String(285, 89, "BASE CROSS-FOOT (2)", fontName='Helvetica-Bold', fontSize=7.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    d2.add(String(285, 65, "1-1/2\" x 3-1/2\" x 8-1/2\" | Bridges runner pairs", fontName='Helvetica', fontSize=6.8, fillColor=MEDIUM_GREY, textAnchor='middle'))

    d2.add(Circle(420, 93, 9, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d2.add(String(420, 107, "TOP HANDLE DOWEL", fontName='Helvetica-Bold', fontSize=7.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))
    d2.add(String(420, 73, "1-1/4\" dia. x 8-1/2\"", fontName='Helvetica', fontSize=6.8, fillColor=MEDIUM_GREY, textAnchor='middle'))

    story.append(d2)

    # ==================================================================
    # PAGE 3: SIDE ELEVATIONS & FOLDING KINEMATICS
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("Folding Drawhorse &mdash; side elevations &amp; folding action", page_header_style))
    
    hr3 = Drawing(504, 3)
    draw_header_rule(hr3, y=1, width=504)
    story.append(hr3)
    story.append(Spacer(1, 4))

    d3 = Drawing(504, 650)

    # ------------------------------------------------------------------
    # TOP ELEVATION: ERECTED WORKING POSITION (DEPLOYED)
    # ------------------------------------------------------------------
    # Set e_oy = 350 pt (clean vertical separation)
    e_ox, e_oy = 60, 350
    d3.add(Line(e_ox - 20, e_oy, e_ox + 380, e_oy, strokeColor=DIM_LINE_COL, strokeWidth=0.8))
    d3.add(String(e_ox - 10, e_oy - 10, "SHOP FLOOR", fontName='Helvetica', fontSize=6.5, fillColor=MEDIUM_GREY))

    # Base Runner resting flat on floor
    d3.add(Rect(e_ox, e_oy, 195, 20, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d3.add(String(e_ox + 100, e_oy + 6, "BASE RUNNER (FLAT)", fontName='Helvetica', fontSize=6.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))

    # Upright Tower
    u_base_x = e_ox + 10
    u_h_pt = 250
    d3.add(Rect(u_base_x, e_oy + 5, 38, u_h_pt, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    piv_x = u_base_x + 19
    piv_y = e_oy + 5 + u_h_pt - 22.5
    d3.add(Circle(piv_x, piv_y, 4, fillColor=METAL_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d3.add(String(piv_x + 8, piv_y - 2.5, "1/2\" MAIN PIVOT BOLT", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN))

    # Top Carry Handle
    d3.add(Circle(u_base_x + 19, e_oy + 5 + u_h_pt - 8, 5, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))

    # Work Table Ramp (Cantilevered backwards at 14 deg slope)
    ramp_ang = math.radians(14)
    dx = 210 * math.cos(ramp_ang)
    dy = - 210 * math.sin(ramp_ang)
    ramp_end_x = piv_x + dx
    ramp_end_y = piv_y + dy
    th = 11.25
    rx1, ry1 = piv_x, piv_y
    rx2, ry2 = ramp_end_x, ramp_end_y
    rx3, ry3 = ramp_end_x + th*math.sin(ramp_ang), ramp_end_y - th*math.cos(ramp_ang)
    rx4, ry4 = piv_x + th*math.sin(ramp_ang), piv_y - th*math.cos(ramp_ang)
    d3.add(Polygon([rx1, ry1, rx2, ry2, rx3, ry3, rx4, ry4], fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))

    # Underside Stop Cleat
    c_dist = 82.5
    cx1 = piv_x + c_dist * math.cos(ramp_ang) + th*math.sin(ramp_ang)
    cy1 = piv_y - c_dist * math.sin(ramp_ang) - th*math.cos(ramp_ang)
    cx2 = cx1 + 18.75 * math.cos(ramp_ang)
    cy2 = cy1 - 18.75 * math.sin(ramp_ang)
    cx3 = cx2 + 11.25 * math.sin(ramp_ang)
    cy3 = cy2 - 11.25 * math.cos(ramp_ang)
    cx4 = cx1 + 11.25 * math.sin(ramp_ang)
    cy4 = cy1 - 11.25 * math.cos(ramp_ang)
    d3.add(Polygon([cx1, cy1, cx2, cy2, cx3, cy3, cx4, cy4], fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))

    # Diagonal Prop Strut
    prop_base_x = e_ox + 45
    prop_base_y = e_oy + 10
    d3.add(Circle(prop_base_x, prop_base_y, 3.5, fillColor=METAL_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d3.add(Polygon([
        prop_base_x - 5, prop_base_y - 5,
        cx1 - 3, cy1 - 3,
        cx1 + 10, cy1 + 8,
        prop_base_x + 10, prop_base_y + 8
    ], fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d3.add(String((prop_base_x + cx1)/2 - 25, (prop_base_y + cy1)/2, "PROP STRUT (48°)", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN))

    # Self-Wedging Clamp Jaw
    d3.add(Polygon([
        piv_x - 5, piv_y + 5,
        piv_x + 25, piv_y + 12,
        piv_x + 22, piv_y + 35,
        piv_x - 8, piv_y + 30
    ], fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d3.add(Line(piv_x - 5, piv_y + 5, piv_x + 25, piv_y + 12, strokeColor=TIMBER_BROWN, strokeWidth=2.0))

    # Workpiece
    d3.add(Rect(piv_x - 25, piv_y + 2, 110, 8, fillColor=colors.Color(0.98, 0.95, 0.8), strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    d3.add(String(piv_x + 40, piv_y + 14, "WORKPIECE", fontName='Helvetica-Bold', fontSize=6.5, fillColor=DARK_CHARCOAL))

    # Force Vectors
    # Horizontal drawknife pull arrow on workpiece
    d3.add(Line(piv_x + 95, piv_y + 16, piv_x + 55, piv_y + 16, strokeColor=colors.red, strokeWidth=1.5))
    d3.add(Polygon([piv_x + 55, piv_y + 16, piv_x + 62, piv_y + 19, piv_x + 62, piv_y + 13], fillColor=colors.red, strokeColor=colors.red))
    d3.add(String(piv_x + 75, piv_y + 22, "DRAWKNIFE PULL", fontName='Helvetica-Bold', fontSize=6.5, fillColor=colors.red, textAnchor='middle'))

    # Downward clamping normal force arrow on jaw
    d3.add(Line(piv_x + 10, piv_y + 25, piv_x + 10, piv_y + 12, strokeColor=TIMBER_BROWN, strokeWidth=1.5))
    d3.add(Polygon([piv_x + 10, piv_y + 12, piv_x + 7, piv_y + 17, piv_x + 13, piv_y + 17], fillColor=TIMBER_BROWN, strokeColor=TIMBER_BROWN))
    d3.add(String(piv_x + 10, piv_y + 27, "AUTO-CLAMP BITE", fontName='Helvetica-Bold', fontSize=6.0, fillColor=TIMBER_BROWN, textAnchor='middle'))

    # Chair silhouette
    chair_x = e_ox + 210
    chair_seat_y = e_oy + 130
    d3.add(Line(chair_x, e_oy, chair_x, chair_seat_y, strokeColor=CHAIR_LINE, strokeWidth=1.0, strokeDashArray=[2,2]))
    d3.add(Line(chair_x + 40, e_oy, chair_x + 40, chair_seat_y + 120, strokeColor=CHAIR_LINE, strokeWidth=1.0, strokeDashArray=[2,2]))
    d3.add(Line(chair_x - 10, chair_seat_y, chair_x + 45, chair_seat_y, strokeColor=CHAIR_LINE, strokeWidth=1.5, strokeDashArray=[2,2]))
    d3.add(String(chair_x + 20, chair_seat_y + 8, "STANDARD CHAIR (17\"-18\")", fontName='Helvetica', fontSize=6.5, fillColor=MEDIUM_GREY, textAnchor='middle'))

    draw_dim_line(d3, u_base_x, e_oy, u_base_x, piv_y + 20, "34\" total height", offset=-22, is_vert=True)
    draw_dim_line(d3, e_ox, e_oy, e_ox + 195, e_oy, "26\" base runner", offset=-18)
    draw_dim_line(d3, ramp_end_x, e_oy, ramp_end_x, ramp_end_y, "20\" working height", offset=18, is_vert=True)

    d3.add(String(e_ox, e_oy + u_h_pt + 34, "1. ERECTED WORKING ELEVATION (DEPLOYED)", fontName='Helvetica-Bold', fontSize=9.5, fillColor=TIMBER_BROWN))
    d3.add(String(e_ox, e_oy + u_h_pt + 22, "Operator sits comfortably on standard chair; pulling drawknife locks workpiece into wedge jaw.", fontName='Helvetica', fontSize=7.5, fillColor=MEDIUM_GREY))

    # ------------------------------------------------------------------
    # BOTTOM ELEVATION: FOLDED STORAGE POSITION (STOWED)
    # ------------------------------------------------------------------
    f_ox, f_oy = 60, 25
    d3.add(Line(f_ox - 20, f_oy, f_ox + 380, f_oy, strokeColor=DIM_LINE_COL, strokeWidth=0.8))

    fu_x = f_ox + 40
    d3.add(Rect(fu_x, f_oy + 5, 38, u_h_pt, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d3.add(Rect(fu_x + 8, f_oy + 30, 22, 210, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d3.add(Rect(fu_x + 12, f_oy + 15, 14, 180, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=0.6))
    d3.add(Rect(fu_x - 12, f_oy + 5, 12, 195, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))

    d3.add(Circle(fu_x + 19, f_oy + 5 + u_h_pt - 8, 5, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d3.add(String(fu_x + 19, f_oy + u_h_pt + 10, "BALANCED CARRY HANDLE", fontName='Helvetica-Bold', fontSize=6.8, fillColor=DARK_CHARCOAL, textAnchor='middle'))

    draw_dim_line(d3, fu_x - 12, f_oy, fu_x + 38, f_oy, "8\" deep", offset=-18)
    draw_dim_line(d3, fu_x - 12, f_oy, fu_x - 12, f_oy + u_h_pt + 5, "36\" folded height", offset=-20, is_vert=True)

    # Kinematic Step Flow Callouts
    k_x = f_ox + 215
    d3.add(String(k_x, f_oy + 210, "2-SECOND FOLDING SEQUENCE", fontName='Helvetica-Bold', fontSize=9, fillColor=TIMBER_BROWN))
    d3.add(String(k_x, f_oy + 188, "Step 1: Lift ramp slightly — disengages diagonal prop strut", fontName='Helvetica', fontSize=7.8, fillColor=DARK_CHARCOAL))
    d3.add(String(k_x, f_oy + 168, "Step 2: Prop strut swings down flat into base channel", fontName='Helvetica', fontSize=7.8, fillColor=DARK_CHARCOAL))
    d3.add(String(k_x, f_oy + 148, "Step 3: Work table swings down 90° vertically between uprights", fontName='Helvetica', fontSize=7.8, fillColor=DARK_CHARCOAL))
    d3.add(String(k_x, f_oy + 128, "Step 4: Base runners pivot up flat against the tower frame", fontName='Helvetica', fontSize=7.8, fillColor=DARK_CHARCOAL))
    d3.add(String(k_x, f_oy + 98, "• Ready to stow behind shop door, under bench, or in vehicle trunk.", fontName='Helvetica-Bold', fontSize=7.8, fillColor=TIMBER_BROWN))

    arc_piv_x = fu_x + 19
    arc_piv_y = f_oy + 5 + u_h_pt - 22.5
    d3.add(Circle(arc_piv_x, arc_piv_y, 3, fillColor=METAL_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d3.add(Line(arc_piv_x, arc_piv_y, arc_piv_x + 65, arc_piv_y - 18, strokeColor=TIMBER_BROWN, strokeWidth=0.8, strokeDashArray=[3,3]))
    d3.add(String(arc_piv_x + 70, arc_piv_y - 20, "90° swing", fontName='Helvetica', fontSize=6.5, fillColor=TIMBER_BROWN))

    d3.add(String(f_ox, f_oy + u_h_pt + 32, "2. FOLDED STORAGE ELEVATION (STOWED)", fontName='Helvetica-Bold', fontSize=9.5, fillColor=TIMBER_BROWN))
    d3.add(String(f_ox, f_oy + u_h_pt + 20, "Entire machine collapses into an ultra-compact 8\" x 10\" x 36\" vertical column for effortless transport.", fontName='Helvetica', fontSize=7.5, fillColor=MEDIUM_GREY))

    story.append(d3)

    # ==================================================================
    # PAGE 4: JOINERY SCHEDULE, HARDWARE & MECHANISM DETAIL
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("Folding Drawhorse &mdash; joinery schedule &amp; hardware", page_header_style))
    
    hr4 = Drawing(504, 3)
    draw_header_rule(hr4, y=1, width=504)
    story.append(hr4)
    story.append(Spacer(1, 4))

    # Mechanism Detail Drawing
    d4 = Drawing(504, 185)

    ch_x, ch_y = 45, 10
    d4.add(Rect(ch_x, ch_y + 40, 230, 18, fillColor=WOOD_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d4.add(String(ch_x + 115, ch_y + 45, "WORK TABLE / RAMP SURFACE", fontName='Helvetica-Bold', fontSize=7.0, fillColor=DARK_CHARCOAL, textAnchor='middle'))

    d4.add(Circle(ch_x + 105, ch_y + 72, 14, fillColor=colors.Color(0.98, 0.95, 0.8), strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d4.add(String(ch_x + 105, ch_y + 69, "BILLET", fontName='Helvetica-Bold', fontSize=6.8, fillColor=DARK_CHARCOAL, textAnchor='middle'))

    jaw_pts_detail = [
        ch_x + 55, ch_y + 82,
        ch_x + 160, ch_y + 110,
        ch_x + 150, ch_y + 145,
        ch_x + 45, ch_y + 132
    ]
    d4.add(Polygon(jaw_pts_detail, fillColor=WOOD_CLEAT, strokeColor=DARK_CHARCOAL, strokeWidth=1.0))
    d4.add(Line(ch_x + 55, ch_y + 80, ch_x + 160, ch_y + 108, strokeColor=TIMBER_BROWN, strokeWidth=2.2))
    d4.add(Circle(ch_x + 70, ch_y + 128, 3.8, fillColor=METAL_FILL, strokeColor=DARK_CHARCOAL, strokeWidth=0.8))
    d4.add(String(ch_x + 70, ch_y + 137, "JAW PIVOT", fontName='Helvetica-Bold', fontSize=6.5, fillColor=DARK_CHARCOAL, textAnchor='middle'))

    # Pull vector
    d4.add(Line(ch_x + 135, ch_y + 72, ch_x + 185, ch_y + 72, strokeColor=colors.red, strokeWidth=1.6))
    d4.add(Polygon([ch_x + 185, ch_y + 72, ch_x + 178, ch_y + 76, ch_x + 178, ch_y + 68], fillColor=colors.red, strokeColor=colors.red))
    d4.add(String(ch_x + 160, ch_y + 78, "PULL FORCE (F_pull)", fontName='Helvetica-Bold', fontSize=6.5, fillColor=colors.red, textAnchor='middle'))

    # Tangent pinch force vector
    d4.add(Line(ch_x + 105, ch_y + 115, ch_x + 105, ch_y + 88, strokeColor=TIMBER_BROWN, strokeWidth=1.6))
    d4.add(Polygon([ch_x + 105, ch_y + 88, ch_x + 102, ch_y + 95, ch_x + 108, ch_y + 95], fillColor=TIMBER_BROWN, strokeColor=TIMBER_BROWN))
    d4.add(String(ch_x + 115, ch_y + 108, "DOWNWARD BITE", fontName='Helvetica-Bold', fontSize=6.5, fillColor=TIMBER_BROWN, textAnchor='start'))

    # Contact angle label
    d4.add(Line(ch_x + 55, ch_y + 80, ch_x + 160, ch_y + 80, strokeColor=MEDIUM_GREY, strokeWidth=0.5, strokeDashArray=[2,2]))
    d4.add(String(ch_x + 138, ch_y + 89, "15° wedge angle", fontName='Helvetica', fontSize=6.5, fillColor=MEDIUM_GREY))

    # Explanatory text box
    tx_x = ch_x + 245
    d4.add(String(tx_x, ch_y + 155, "PHYSICS OF SELF-WEDGING JAW", fontName='Helvetica-Bold', fontSize=8.2, fillColor=TIMBER_BROWN))
    d4.add(String(tx_x, ch_y + 139, "1. Wedge Geometry: Contact face raked at 15° relative to the ramp.", fontName='Helvetica', fontSize=6.8, fillColor=DARK_CHARCOAL))
    d4.add(String(tx_x, ch_y + 124, "2. Mechanical Advantage: Pulling rearward drags the cam tighter:", fontName='Helvetica', fontSize=6.8, fillColor=DARK_CHARCOAL))
    d4.add(String(tx_x + 12, ch_y + 113, "F_clamp = F_pull / tan(15°). The harder you pull, the tighter it bites.", fontName='Helvetica-Bold', fontSize=6.8, fillColor=TIMBER_BROWN))
    d4.add(String(tx_x, ch_y + 98, "3. Instant Release: Pushing wood forward 1/8\" frees the wedge bite.", fontName='Helvetica', fontSize=6.8, fillColor=DARK_CHARCOAL))
    d4.add(String(tx_x, ch_y + 83, "4. Non-Marring: Vegetable-tanned leather pad protects turned work.", fontName='Helvetica', fontSize=6.8, fillColor=DARK_CHARCOAL))

    d4.add(String(ch_x, ch_y + 170, "CLAMP THROAT SECTION — SELF-WEDGING CAM ACTION", fontName='Helvetica-Bold', fontSize=9.0, fillColor=TIMBER_BROWN))

    story.append(d4)
    story.append(Spacer(1, 4))

    # Joinery schedule table
    story.append(Paragraph("Joinery schedule &amp; critical tolerances", section_heading_style))
    joinery_data = [
        [th_cell("Joint / Feature"), th_cell("Location"), th_cell("Hole / Cut Size"), th_cell("Setback & Reference"), th_cell("Mating Part & Function")],
        [p_cell("Main Ramp Pivot Hole", True), p_cell("Uprights (2)"), p_cell("1/2\" dia. through (0.500\")"), p_cell("3\" down from top, centered"), p_cell("Takes 1/2\" &times; 7\" bolt; allows 90&deg; ramp rotation")],
        [p_cell("Ramp Pivot Hole", True), p_cell("Work Table"), p_cell("1/2\" dia. through (0.500\")"), p_cell("1-1/2\" from front, 1\" below top"), p_cell("Rotates on 1/2\" main bolt; snug, no wobble")],
        [p_cell("Base Runner Hinge", True), p_cell("Uprights & Runners"), p_cell("3/8\" dia. through (0.375\")"), p_cell("2\" from bottom, 2\" from front"), p_cell("Takes 3/8\" &times; 4\" hinge bolt; allows runners to fold")],
        [p_cell("Prop Strut Base Pin", True), p_cell("Base Runners (2)"), p_cell("3/8\" dia. through (0.375\")"), p_cell("6\" from front end of runners"), p_cell("Carries 3/8\" cross-bolt for strut lower pivot")],
        [p_cell("Prop Strut Birdsmouth", True), p_cell("Prop Top End"), p_cell("45&deg; notch, 1-1/2\" deep"), p_cell("Matches slope of stop cleat"), p_cell("Wedges against table cleat; locks table under load")],
        [p_cell("Table Stop Cleat", True), p_cell("Ramp Underside"), p_cell("1-1/2\" &times; 2-1/2\" solid block"), p_cell("Front edge 11\" back from pivot"), p_cell("Glued & screwed; receives top of diagonal prop strut")],
        [p_cell("Top Handle Bore", True), p_cell("Uprights (2)"), p_cell("1-1/4\" blind bore, 3/4\" deep"), p_cell("1\" down from top, centered"), p_cell("Captures 1-1/4\" dowel; doubles as structural top tie")]
    ]
    joinery_table = Table(joinery_data, colWidths=[105, 80, 95, 100, 124])
    joinery_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), TIMBER_BROWN),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, TABLE_ALT_BG]),
        ('GRID', (0,0), (-1,-1), 0.4, TABLE_GRID),
        ('TOPPADDING', (0,0), (-1,-1), 2.0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.0),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(joinery_table)
    story.append(Spacer(1, 4))

    # Hardware & Fasteners Table
    story.append(Paragraph("Hardware &amp; fasteners schedule", section_heading_style))
    hw_data = [
        [th_cell("Item"), th_cell("Qty"), th_cell("Specification"), th_cell("Purpose & Assembly Notes")],
        [p_cell("Main Ramp Pivot Bolt", True), p_cell("1"), p_cell("1/2\"-13 &times; 7\" Grade 5 Hex Bolt"), p_cell("Through uprights & ramp; 2 fender washers + nylon locknut")],
        [p_cell("Base Runner Hinge Bolts", True), p_cell("2"), p_cell("3/8\"-16 &times; 4\" Hex Bolts"), p_cell("Hinges base runners to upright legs; washers + nylon locknuts")],
        [p_cell("Prop Strut Cross-Pin", True), p_cell("1"), p_cell("3/8\"-16 &times; 5-1/2\" Bolt or Steel Rod"), p_cell("Spans runners; prop strut swings freely on this axis")],
        [p_cell("Jaw Bias Shock Cord", True), p_cell("1"), p_cell("1/4\" Elastic Shock Cord, 16\" loop"), p_cell("Provides gentle forward tension to keep jaw resting on stock")],
        [p_cell("Assembly Timber Screws", True), p_cell("24"), p_cell("#9 &times; 2-1/2\" Star-Drive (GRK/Spax)"), p_cell("Fastens stop cleat, base cross-ties, and handle sockets")],
        [p_cell("Jaw Lining Leather", True), p_cell("1"), p_cell("4-6 oz Vegetable Leather (2-1/2 &times; 5-1/2\")"), p_cell("Contact cement to jaw bottom; high friction, non-marring")]
    ]
    hw_table = Table(hw_data, colWidths=[105, 24, 165, 210])
    hw_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), TIMBER_BROWN),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, TABLE_ALT_BG]),
        ('GRID', (0,0), (-1,-1), 0.4, TABLE_GRID),
        ('TOPPADDING', (0,0), (-1,-1), 2.0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.0),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(hw_table)
    story.append(Spacer(1, 3))

    critical_rule_html = (
        "<b>Critical order of operations note:</b> Always clamp the two Upright Legs face-to-face and drill the 1/2\" pivot "
        "holes together on a drill press. If these holes are out of square by even 1/16\", the ramp will bind during folding."
    )
    story.append(Paragraph(critical_rule_html, callout_style))

    # ==================================================================
    # PAGE 5: STEP-BY-STEP BUILD SEQUENCE & TUNING GUIDE
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("Folding Drawhorse &mdash; step-by-step build &amp; tuning", page_header_style))
    
    hr5 = Drawing(504, 3)
    draw_header_rule(hr5, y=1, width=504)
    story.append(hr5)
    story.append(Spacer(1, 4))

    story.append(Paragraph("Build sequence &mdash; 14 steps", section_heading_style))

    steps = [
        "<b>1. Select and mill stock:</b> Joint and plane your 2&times;6 and 2&times;4 boards flat and straight. Straight grain is especially important for the upright legs and the diagonal prop strut, which bear heavy bending loads.",
        "<b>2. Cut uprights to length:</b> Cut the two Upright Legs to exactly 34\". Square both ends cleanly.",
        "<b>3. Pair-drill upright pivot holes:</b> Clamp the two uprights together edge-to-edge. Mark the 1/2\" pivot center 3\" down from the top edge and 2-3/4\" from the edge. Bore through both simultaneously on the drill press for dead-accurate alignment.",
        "<b>4. Bore handle sockets and base hinge holes:</b> While still paired, bore the 1-1/4\" blind handle sockets 3/4\" deep (1\" down from top), and drill the 3/8\" base hinge holes 2\" up from the bottom.",
        "<b>5. Taper the work ramp:</b> Cut the Work Table board to 28\". On the rear 16\", taper both sides inward from 5-1/2\" down to 4-1/2\" at the carver end. Round the rear edge with a 1/4\" radius for lap comfort.",
        "<b>6. Bore ramp pivot hole:</b> Mark the front of the ramp 1-1/2\" in from the end and 1\" down from the top face. Bore a 1/2\" through-hole perpendicular to the edge.",
        "<b>7. Install the stop cleat:</b> Cut the hardwood stop cleat (1-1/2\" &times; 2-1/2\" &times; 5-1/2\"). Pre-drill countersunk clearance holes, apply PVA or polyurethane glue, and fasten it to the ramp underside with its front face exactly 11\" back from the pivot hole using four 2-1/2\" timber screws.",
        "<b>8. Cut the diagonal prop strut:</b> Cut the 2&times;4 prop strut to 24\". Bore the 3/8\" pivot hole 1-1/2\" from the bottom end. At the top end, cut the 45&deg; birdsmouth notch on the bandsaw or tablesaw.",
        "<b>9. Build the base runner frame:</b> Cut the two runners to 26\". Drill the 3/8\" upright hinge holes 2\" from the front, and the 3/8\" prop pin holes 6\" from the front. Screw the cross-foot spacers between the runners at the front and rear.",
        "<b>10. Shape the self-wedging jaw:</b> Cut the hardwood jaw block to 5-1/2\" wide. Bandsaw the 15&deg; bottom wedge ramp and bore the 3/8\" pivot hole. Glue 4-6 oz vegetable-tanned leather to the bottom ramp using contact cement, rough side out.",
        "<b>11. Dry-assemble and test kinematics:</b> Slide the 1/2\" bolt through uprights and ramp; install the 3/8\" hinge bolts and the prop strut pin. Swing the ramp up and engage the prop into the cleat. Verify the 14&deg; incline.",
        "<b>12. Install top handle &amp; shock cord:</b> Glue and screw the 1-1/4\" hardwood handle into the top sockets. Attach a loop of 1/4\" shock cord to bias the jaw lightly against stock.",
        "<b>13. Test cut with drawknife:</b> Place a scrap square spindle on the ramp, push it under the jaw, and pull with the drawknife. The jaw should instantly cam downward and lock the timber tight.",
        "<b>14. Finish &amp; lubricate pivots:</b> Disassemble, sand all surfaces to 180-grit, break all sharp corners, and apply two coats of boiled linseed oil or Danish oil (avoid film finishes that gum up sliding wood). Wax the pivot contact areas."
    ]

    for step in steps:
        story.append(Paragraph(step, bullet_style))

    story.append(Spacer(1, 4))
    story.append(Paragraph("Fit, tuning &amp; troubleshooting", section_heading_style))

    story.append(Paragraph("&bull; <b>If the jaw doesn't bite immediately:</b> Check the leather pad. If it is slick or glazed, scuff it with 80-grit sandpaper or dust it with powdered rosin. Also ensure the jaw pivot swings freely without binding.", bullet_style))
    story.append(Paragraph("&bull; <b>Adjusting working height:</b> If you carve from an exceptionally low stool (15\") or a high drafting chair (24\"), simply re-drill the prop strut base pin hole 1\" forward (lowers ramp) or 1\" backward (raises ramp).", bullet_style))
    story.append(Paragraph("&bull; <b>Storage latch:</b> A simple velcro strap, brass hook-and-eye, or neodymium magnet can be added between the upright and ramp to hold the unit firmly closed when carrying in the car trunk.", bullet_style))
    story.append(Paragraph("&bull; <b>Safe drawknifing practice:</b> When pulling towards the body, always keep elbows tucked, pull with the back and lats rather than the wrists, and maintain a 2\" safety stop zone at the near end of the workpiece.", bullet_style))

    doc.build(story)
    print(f"SUCCESS: Generated {filename}")

if __name__ == '__main__':
    out_pdf = r"C:\Users\v-mariorivas\Downloads\Woodworking\folding-drawhorse-plans.pdf"
    build_pdf(out_pdf)
