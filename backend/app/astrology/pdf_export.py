"""Real PDF Kundli Report generator using ReportLab."""
from __future__ import annotations

import io
from typing import Any, Dict

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_kundli_pdf(report_data: Dict[str, Any], birth_info: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "VedicTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#1E1B4B"),
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "VedicH2",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#4C1D95"),
        spaceBefore=10,
        spaceAfter=4,
    )
    normal = styles["Normal"]
    small = ParagraphStyle("Small", parent=normal, fontSize=8.5, textColor=colors.HexColor("#334155"))

    elements = []
    elements.append(Paragraph("VEDIC AI – Vedic Kundli & Birth Chart Report", title_style))
    elements.append(
        Paragraph(
            f"<b>Name:</b> {birth_info.get('full_name', '')} &nbsp;|&nbsp; "
            f"<b>DOB:</b> {birth_info.get('date_of_birth', '')} &nbsp;|&nbsp; "
            f"<b>Time:</b> {birth_info.get('time_of_birth', '')}",
            normal,
        )
    )
    elements.append(
        Paragraph(
            f"<b>Birth Place:</b> {birth_info.get('birth_city', '')}, {birth_info.get('birth_state', '')}, "
            f"{birth_info.get('birth_country', '')} ({birth_info.get('latitude')}, {birth_info.get('longitude')}) "
            f"&nbsp;|&nbsp; <b>TZ:</b> {birth_info.get('timezone', '')}",
            normal,
        )
    )
    elements.append(
        Paragraph(
            f"<b>Ayanamsa:</b> {report_data.get('ayanamsa', 'LAHIRI')} ({report_data.get('ayanamsa_value', '')}°) &nbsp;|&nbsp; "
            f"<b>Ascendant (Lagna):</b> {report_data.get('ascendant_sign', '')} &nbsp;|&nbsp; "
            f"<b>Moon Sign:</b> {report_data.get('moon_sign', '')} ({report_data.get('moon_nakshatra', '')} P{report_data.get('moon_pada', '')}) &nbsp;|&nbsp; "
            f"<b>Sun Sign:</b> {report_data.get('sun_sign', '')}",
            normal,
        )
    )
    elements.append(Spacer(1, 0.3 * cm))

    # Planetary Positions Table
    elements.append(Paragraph("Planetary Positions (Sidereal Zodiac)", h2_style))
    p_rows = [["Planet", "Sign (Rashi)", "Degree", "House", "Nakshatra (Pada)", "Status", "Dignity"]]
    for p in report_data.get("planets", []):
        p_rows.append([
            p["planet_name"],
            p["sign"],
            f"{p['degree_in_sign']:.2f}°",
            f"H{p['house']}",
            f"{p['nakshatra']} (P{p['nakshatra_pada']})",
            "Retro (R)" if p.get("is_retrograde") else "Direct",
            p.get("dignity", ""),
        ])
    t = Table(p_rows, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E1B4B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#FDE68A")),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(t)

    # Yogas & Doshas
    yd = report_data.get("yogas_doshas_json", {})
    elements.append(Paragraph("Yogas & Doshas Summary", h2_style))
    for y in yd.get("yogas", []):
        elements.append(Paragraph(f"• <b>{y['name']} ({'Present' if y['present'] else 'Absent'}):</b> {y['explanation']}", small))
    for d in yd.get("doshas", []):
        elements.append(Paragraph(f"• <b>{d['name']} ({d.get('severity', '')}):</b> {d['explanation']}", small))

    # Current Dasha & Timeline
    dasha = report_data.get("dasha_json", {})
    cm_d = dasha.get("current_mahadasha", {})
    ca_d = dasha.get("current_antardasha", {})
    elements.append(Paragraph("Vimshottari Dasha Summary", h2_style))
    elements.append(
        Paragraph(
            f"<b>Current Mahadasha:</b> {cm_d.get('planet', '')} ({cm_d.get('start_date', '')} to {cm_d.get('end_date', '')}) &nbsp;|&nbsp; "
            f"<b>Current Antardasha:</b> {ca_d.get('planet', '')} ({ca_d.get('start_date', '')} to {ca_d.get('end_date', '')})",
            normal,
        )
    )
    d_rows = [["Mahadasha Lord", "Start Date", "End Date", "Duration (Yrs)", "Status"]]
    for m in dasha.get("mahadashas", [])[:9]:
        d_rows.append([
            m["planet"],
            m["start_date"],
            m["end_date"],
            str(m["effective_years"]),
            m["status"].capitalize(),
        ])
    dt_table = Table(d_rows, repeatRows=1)
    dt_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312E81")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#FDE68A")),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(Spacer(1, 0.2 * cm))
    elements.append(dt_table)

    elements.append(Spacer(1, 0.4 * cm))
    elements.append(
        Paragraph(
            "<i>Disclaimer: Astrology is a traditional cultural and interpretive belief system, not scientifically established predictive certainty. "
            "No guarantees are made regarding future events, health, finance, marriage, or career.</i>",
            small,
        )
    )

    doc.build(elements)
    return buffer.getvalue()


def generate_numerology_pdf(data: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.5 * cm, leftMargin=1.5 * cm, topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("NumTitle", parent=styles["Heading1"], fontSize=18, textColor=colors.HexColor("#1E1B4B"), spaceAfter=6)
    h2 = ParagraphStyle("NumH2", parent=styles["Heading2"], fontSize=12, textColor=colors.HexColor("#4C1D95"), spaceBefore=10, spaceAfter=4)
    normal = styles["Normal"]
    small = ParagraphStyle("NumSmall", parent=normal, fontSize=8.5, textColor=colors.HexColor("#334155"))

    interp = data.get("interpretations", {})
    m = interp.get("mulank", {})
    b = interp.get("bhagyank", {})
    py = interp.get("personal_year_theme", {})

    elements = [
        Paragraph("VEDIC AI – Numerology & Lo Shu Grid Report", title_style),
        Paragraph(f"<b>Name:</b> {data.get('full_name')} &nbsp;|&nbsp; <b>DOB:</b> {data.get('date_of_birth')}", normal),
        Spacer(1, 0.25 * cm),
        Paragraph("Core Numbers", h2),
        Paragraph(f"• <b>Mulank (Birth Number):</b> {data.get('mulank')} – {m.get('planet', '')}: {m.get('trait', '')}", small),
        Paragraph(f"• <b>Bhagyank (Destiny Number):</b> {data.get('bhagyank')} – {b.get('planet', '')}: {b.get('trait', '')}", small),
        Paragraph(f"• <b>Chaldean Name Number:</b> {data.get('name_number_chaldean')} &nbsp;|&nbsp; <b>Pythagorean Name Number:</b> {data.get('name_number_pythagorean')}", small),
        Paragraph(f"• <b>Personal Year ({py.get('year', '')}):</b> {py.get('number', '')} – {py.get('guidance', '')}", small),
        Paragraph(f"• <b>Lucky Colors & Days:</b> {m.get('lucky_colors', '')} | {m.get('lucky_days', '')}", small),
        Spacer(1, 0.25 * cm),
        Paragraph("Lo Shu Grid", h2),
    ]
    rows = []
    for row in data.get("loshu_grid", {}).get("rows", []):
        rows.append([f"{cell['num']} (x{cell['count']})" if cell["count"] > 0 else f"{cell['num']} (Missing)" for cell in row])
    if rows:
        tbl = Table(rows, colWidths=[4.5 * cm, 4.5 * cm, 4.5 * cm])
        tbl.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#4C1D95")),
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        elements.append(tbl)

    elements.append(Spacer(1, 0.35 * cm))
    elements.append(Paragraph(f"<i>{data.get('disclaimer', '')}</i>", small))
    doc.build(elements)
    return buffer.getvalue()


def generate_matching_pdf(match_data: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.5 * cm, leftMargin=1.5 * cm, topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("MatchTitle", parent=styles["Heading1"], fontSize=18, textColor=colors.HexColor("#1E1B4B"), spaceAfter=6)
    h2 = ParagraphStyle("MatchH2", parent=styles["Heading2"], fontSize=12, textColor=colors.HexColor("#4C1D95"), spaceBefore=10, spaceAfter=4)
    normal = styles["Normal"]
    small = ParagraphStyle("MatchSmall", parent=normal, fontSize=8.5, textColor=colors.HexColor("#334155"))

    elements = [
        Paragraph("VEDIC AI – Ashtakoota Kundli Matching Report", title_style),
        Paragraph(f"<b>Pair:</b> {match_data.get('person1_name')} &amp; {match_data.get('person2_name')}", normal),
        Paragraph(f"<b>Total Score:</b> {match_data.get('total_guna_score')} / {match_data.get('max_guna_score')}", normal),
        Spacer(1, 0.25 * cm),
        Paragraph("Ashtakoota Breakdown", h2),
    ]
    k_rows = [["Koota", "Person 1", "Person 2", "Score", "Notes"]]
    for k in match_data.get("ashtakoota", {}).get("kootas", []):
        k_rows.append([k["name"], str(k["person1"]), str(k["person2"]), f"{k['score']} / {k['max']}", k["description"][:70]])
    tbl = Table(k_rows, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E1B4B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#FDE68A")),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(tbl)
    elements.append(Spacer(1, 0.25 * cm))
    elements.append(Paragraph(match_data.get("interpretation", ""), small))
    doc.build(elements)
    return buffer.getvalue()


def generate_calendar_pdf(cal_data: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.2 * cm, leftMargin=1.2 * cm, topMargin=1.2 * cm, bottomMargin=1.2 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("CalTitle", parent=styles["Heading1"], fontSize=16, textColor=colors.HexColor("#1E1B4B"), spaceAfter=6)
    elements = [
        Paragraph(f"VEDIC AI – Personal Astrology Calendar ({cal_data.get('month_name')} {cal_data.get('year')})", title_style),
        Spacer(1, 0.2 * cm),
    ]
    rows = [["Date", "Day", "Tithi", "Nakshatra", "Moon Rashi", "Highlights"]]
    for d in cal_data.get("days", []):
        notes = ", ".join(d.get("events", [])) or d.get("personal_status", "")
        rows.append([d["date"], d["weekday"], d["tithi"], d["nakshatra"], d["moon_sign"], notes])
    tbl = Table(rows, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E1B4B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#FDE68A")),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 3.5),
    ]))
    elements.append(tbl)
    doc.build(elements)
    return buffer.getvalue()
