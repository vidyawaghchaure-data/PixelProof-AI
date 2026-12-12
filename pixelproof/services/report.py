"""PDF forensic report generator (reportlab)."""
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (Image, KeepTogether, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

RISK_COLORS = {"High": colors.HexColor("#d92d20"), "Medium": colors.HexColor("#f79009"),
               "Low": colors.HexColor("#12b76a")}


def _bar(pct, width=60 * mm, height=4 * mm):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=colors.HexColor("#eaecf0"), strokeColor=None))
    col = colors.HexColor("#d92d20") if pct >= 60 else colors.HexColor("#f79009") if pct >= 35 else colors.HexColor("#12b76a")
    d.add(Rect(0, 0, width * max(0, min(pct, 100)) / 100, height, fillColor=col, strokeColor=None))
    return d


def _img(path: Path, max_w, max_h):
    with PILImage.open(path) as im:
        w, h = im.size
    s = min(max_w / w, max_h / h)
    return Image(str(path), width=w * s, height=h * s)


def build_pdf(result: dict, out_dir: Path, pdf_path: Path):
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=20, textColor=colors.HexColor("#101828"), alignment=0)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=13, textColor=colors.HexColor("#344054"), spaceBefore=10)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=13)
    small = ParagraphStyle("s", parent=body, fontSize=8, leading=10, textColor=colors.HexColor("#667085"))
    cell = ParagraphStyle("c", parent=body, fontSize=8.5, leading=11)

    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
                            topMargin=14 * mm, bottomMargin=14 * mm,
                            title="PixelProof AI Forensic Report", author="PixelProof AI")
    S = []
    S.append(Paragraph("PixelProof AI - Forensic Report", h1))
    S.append(Paragraph("Image authenticity &amp; deepfake detection", small))
    S.append(Spacer(1, 4 * mm))

    risk = result["risk_level"]
    rc = RISK_COLORS.get(risk, colors.grey)
    top_st = ParagraphStyle("vt", parent=body, leading=17)
    big_st = ParagraphStyle("vb", parent=body, leading=30)
    verdict_tbl = Table([
        [Paragraph(f"<font color='white' size='13'><b>{escape(result['verdict'])}</b></font>", top_st),
         Paragraph(f"<font color='white' size='13'><b>Risk: {risk}</b></font>", top_st)],
        [Paragraph(f"<font color='white' size='22'><b>{result['ai_probability']}%</b></font>"
                   "<font color='white' size='9'>  AI-generated / fake probability</font>", big_st),
         Paragraph(f"<font color='white' size='22'><b>{result['authentic_probability']}%</b></font>"
                   "<font color='white' size='9'>  authentic probability</font>", big_st)],
    ], colWidths=[100 * mm, 74 * mm])
    verdict_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), rc), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    S.append(verdict_tbl)
    S.append(Spacer(1, 3 * mm))
    S.append(Paragraph(escape(result["summary"]), body))

    S.append(Paragraph("File information", h2))
    info = [
        ["File name", result["filename"]], ["Media type", result["media_type"].title()],
        ["Dimensions", f"{result.get('width')} x {result.get('height')} px"],
        ["File size", f"{result['size_bytes']/1024:.1f} KB"],
        ["SHA-256", result["sha256"]], ["Analysed on", result["created_at"]],
        ["Report ID", result["id"]], ["Confidence", result["confidence"]],
    ]
    if result["media_type"] == "video":
        info.insert(3, ["Video", f"{result.get('duration_sec')} s, {result.get('fps')} fps, "
                                 f"{result.get('frames_analyzed')} frames analysed"])
    t = Table([[Paragraph(f"<b>{a}</b>", cell), Paragraph(escape(str(b)), cell)] for a, b in info],
              colWidths=[35 * mm, 139 * mm])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#d0d5dd")),
                           ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f2f4f7"))]))
    S.append(t)

    S.append(Paragraph("Forensic signals", h2))
    rows = [[Paragraph("<b>Signal</b>", cell), Paragraph("<b>Suspicion</b>", cell),
             Paragraph("<b>Finding</b>", cell)]]
    for s in result["signals"]:
        if s["score"] is None:
            rows.append([Paragraph(escape(s["label"]), cell), Paragraph("n/a", cell),
                         Paragraph(escape(s["detail"]), cell)])
        else:
            rows.append([Paragraph(escape(s["label"]), cell),
                         [_bar(s["score"], 28 * mm, 3.5 * mm), Paragraph(f"{s['score']:.0f}%", small)],
                         Paragraph(escape(s["detail"]), cell)])
    st = Table(rows, colWidths=[44 * mm, 32 * mm, 98 * mm], repeatRows=1)
    st.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#d0d5dd")),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f2f4f7")),
                            ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    S.append(st)

    arts = result.get("artifacts", {})
    pics = [("original", "Analysed image" if result["media_type"] == "image" else "Representative frame"),
            ("ela", "Error Level Analysis map"), ("noise", "Noise residual map"),
            ("spectrum", "Frequency spectrum")]
    cells = []
    for key, cap in pics:
        p = out_dir / arts.get(key, "")
        if arts.get(key) and p.exists():
            cells.append([_img(p, 80 * mm, 55 * mm), Paragraph(cap, small)])
        else:
            cells.append(["", ""])
    grid = Table([[cells[0], cells[1]], [cells[2], cells[3]]], colWidths=[87 * mm, 87 * mm])
    grid.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    S.append(KeepTogether([Paragraph("Visual evidence", h2), grid]))

    if result["media_type"] == "video" and arts.get("frames") and (out_dir / arts["frames"]).exists():
        S.append(Paragraph("Sampled frames", h2))
        S.append(_img(out_dir / arts["frames"], 174 * mm, 90 * mm))
        fs = ", ".join(f"#{f['frame']}: {f['ai_probability']}%" for f in result.get("frame_scores", []))
        S.append(Paragraph("Per-frame AI probability - " + escape(fs), small))

    m = result.get("metadata", {})
    S.append(Paragraph("Metadata findings", h2))
    mrows = [["Format", m.get("format") or "-"], ["Camera", m.get("camera") or "none"],
             ["Software", m.get("software") or "none"],
             ["Captured", m.get("datetime_original") or "none"],
             ["AI markers", ", ".join(m.get("ai_markers", [])) or "none found"],
             ["Content credentials (C2PA)", "present" if m.get("content_credentials") else "not found"]]
    mt = Table([[Paragraph(f"<b>{a}</b>", cell), Paragraph(escape(str(b)), cell)] for a, b in mrows],
               colWidths=[45 * mm, 129 * mm])
    mt.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#d0d5dd")),
                            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f2f4f7"))]))
    S.append(mt)

    S.append(Paragraph("Method &amp; limitations", h2))
    S.append(Paragraph(
        "This report combines independent forensic indicators (metadata, sensor noise, frequency spectrum, "
        "error level analysis, texture, face consistency, resolution fingerprint and - when installed - a "
        "trained classifier) into a probability. It is a decision-support tool, not legal proof. Heavy "
        "compression, screenshots, resizing and social-media re-uploads weaken the evidence, and new "
        "generators can evade any detector. Treat scores between 35% and 70% as inconclusive and verify "
        "with the original source.", small))

    def footer(canvas, d):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#667085"))
        canvas.drawString(16 * mm, 8 * mm, f"PixelProof AI | Report {result['id']} | {result['created_at']}")
        canvas.drawRightString(A4[0] - 16 * mm, 8 * mm, f"Page {d.page}")
        canvas.restoreState()

    doc.build(S, onFirstPage=footer, onLaterPages=footer)
