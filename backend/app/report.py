from io import BytesIO
from typing import Dict

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    ListFlowable,
    ListItem,
)


def build_report_pdf(
    essay_text: str, scores: Dict[str, float], feedback: Dict
) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleStyle", parent=styles["Title"], textColor=colors.HexColor("#1a3d7c")
    )
    heading_style = ParagraphStyle(
        "HeadingStyle",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1a3d7c"),
        spaceBefore=14,
        spaceAfter=6,
    )
    body_style = styles["BodyText"]

    story = []
    story.append(Paragraph("AI-Powered Essay Evaluation Report", title_style))
    story.append(Spacer(1, 12))

    score_rows = [
        ["Metric", "Score (out of 10)"],
        ["Overall", scores["overall_score"]],
        ["Grammar", scores["grammar_score"]],
        ["Vocabulary", scores["vocabulary_score"]],
        ["Structure", scores["structure_score"]],
        ["Readability", scores["readability_score"]],
    ]
    table = Table(score_rows, colWidths=[8 * cm, 6 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3d7c")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5fa")]),
                ("ALIGN", (1, 0), (1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)

    story.append(Paragraph("Summary", heading_style))
    story.append(Paragraph(feedback.get("summary", ""), body_style))

    if feedback.get("strengths"):
        story.append(Paragraph("Strengths", heading_style))
        story.append(
            ListFlowable(
                [ListItem(Paragraph(s, body_style)) for s in feedback["strengths"]],
                bulletType="bullet",
            )
        )

    if feedback.get("improvements"):
        story.append(Paragraph("Areas for Improvement", heading_style))
        story.append(
            ListFlowable(
                [
                    ListItem(Paragraph(s, body_style))
                    for s in feedback["improvements"]
                ],
                bulletType="bullet",
            )
        )

    story.append(Paragraph("Grammar Notes", heading_style))
    story.append(Paragraph(feedback.get("grammar_notes", ""), body_style))

    story.append(Paragraph("Vocabulary Notes", heading_style))
    story.append(Paragraph(feedback.get("vocabulary_notes", ""), body_style))

    story.append(Paragraph("Structure Notes", heading_style))
    story.append(Paragraph(feedback.get("structure_notes", ""), body_style))

    if feedback.get("actionable_tip"):
        story.append(Paragraph("Actionable Tip", heading_style))
        story.append(Paragraph(feedback["actionable_tip"], body_style))

    story.append(Paragraph("Submitted Essay Text", heading_style))
    essay_html = essay_text.replace("\n", "<br/>")
    story.append(Paragraph(essay_html, body_style))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
