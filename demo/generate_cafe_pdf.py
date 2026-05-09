"""Generate brewline_cafe.pdf — a knowledge-base document that can be uploaded
to the chatbot backend via the /admin page or POST /docs.

Run:
    pip install reportlab
    python demo/generate_cafe_pdf.py
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, PageBreak
)

OUT = Path(__file__).parent / "brewline_cafe.pdf"

BROWN = colors.HexColor("#8a4b2a")
INK = colors.HexColor("#2a1f17")
MUTED = colors.HexColor("#6b5b4d")
LINE = colors.HexColor("#e8dcc8")
CARD_BG = colors.HexColor("#fffaf2")


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=26, leading=30, textColor=BROWN, spaceAfter=4, alignment=TA_LEFT,
        ),
        "subtitle": ParagraphStyle(
            "subtitle", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=12, textColor=MUTED, spaceAfter=18,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=15, textColor=BROWN, spaceBefore=14, spaceAfter=8,
        ),
        "h3": ParagraphStyle(
            "h3", parent=base["Heading3"], fontName="Helvetica-Bold",
            fontSize=12, textColor=INK, spaceBefore=8, spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body", parent=base["BodyText"], fontName="Helvetica",
            fontSize=10.5, leading=15, textColor=INK, spaceAfter=6,
        ),
        "muted": ParagraphStyle(
            "muted", parent=base["BodyText"], fontName="Helvetica",
            fontSize=9.5, leading=13, textColor=MUTED, spaceAfter=6,
        ),
    }


def menu_table(items):
    rows = [[Paragraph(f"<b>{n}</b><br/><font size=8 color='#6b5b4d'>{d}</font>", S["body"]),
             Paragraph(f"<b>{p}</b>", S["body"])] for (n, d, p) in items]
    t = Table(rows, colWidths=[12 * cm, 3 * cm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def hours_table(rows):
    t = Table(rows, colWidths=[8 * cm, 7 * cm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10.5),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def build():
    doc = SimpleDocTemplate(
        str(OUT), pagesize=A4,
        leftMargin=2.2 * cm, rightMargin=2.2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
        title="Brewline Cafe — Information Pack",
    )
    flow = []

    flow.append(Paragraph("Brewline Cafe", S["title"]))
    flow.append(Paragraph("Information pack — for the website chatbot.", S["subtitle"]))

    # ---- About ----
    flow.append(Paragraph("About us", S["h2"]))
    flow.append(Paragraph(
        "Brewline Cafe is a neighbourhood coffee shop in Indiranagar, Bengaluru, "
        "established in 2019. We roast our own single-origin beans in-house every Tuesday "
        "and bake fresh sourdough, croissants, and banana bread daily. The cafe is fully "
        "vegetarian, and most items can be made eggless on request.", S["body"]))
    flow.append(Paragraph(
        "Our space is designed to be work-friendly: strong wifi, plug points at every table, "
        "and a quiet no-call corner upstairs. Filter coffee refills are free.", S["body"]))

    # ---- Hours ----
    flow.append(Paragraph("Opening hours", S["h2"]))
    flow.append(hours_table([
        ["Monday – Friday", "7:30 am — 10:00 pm"],
        ["Saturday", "8:00 am — 11:00 pm"],
        ["Sunday", "8:00 am — 9:00 pm"],
        ["Public holidays", "9:00 am — 8:00 pm"],
    ]))

    # ---- Contact / location ----
    flow.append(Paragraph("Location & contact", S["h2"]))
    flow.append(Paragraph(
        "<b>Address:</b> 42, 4th Cross, Indiranagar 100ft Road, Bengaluru, Karnataka 560038<br/>"
        "<b>Phone:</b> +91 98450 12345<br/>"
        "<b>Email:</b> hello@brewline.cafe<br/>"
        "<b>Instagram:</b> @brewline.cafe<br/>"
        "<b>Nearest metro:</b> Indiranagar (Purple Line), 7-minute walk.", S["body"]))

    flow.append(PageBreak())

    # ---- Menu ----
    flow.append(Paragraph("Menu", S["h2"]))
    flow.append(Paragraph(
        "All prices in INR. Add ₹20 for oat or almond milk. We are 100% vegetarian. "
        "Most items can be made eggless on request — please ask the barista.", S["muted"]))

    flow.append(Paragraph("Espresso bar", S["h3"]))
    flow.append(menu_table([
        ("Espresso", "Double shot, 30 ml", "₹140"),
        ("Cappuccino", "Espresso, steamed milk, dry foam", "₹220"),
        ("Flat White", "Velvety microfoam over a double shot", "₹240"),
        ("Latte", "Vanilla, hazelnut, or caramel +₹30", "₹240"),
        ("Mocha", "Dark chocolate, espresso, milk", "₹280"),
    ]))

    flow.append(Paragraph("Brew bar", S["h3"]))
    flow.append(menu_table([
        ("South-Indian Filter Coffee", "Chicory blend, served in dabarah. Free refill.", "₹120"),
        ("Pour Over (V60)", "Choose Ethiopia Guji or Coorg Estate", "₹260"),
        ("AeroPress", "Bright, single-cup brew", "₹240"),
        ("Cold Brew", "18-hour steep, served on ice", "₹260"),
        ("Iced Latte", "Double shot over cold milk", "₹250"),
    ]))

    flow.append(Paragraph("Bakes & sweets", S["h3"]))
    flow.append(menu_table([
        ("Butter Croissant", "Laminated 36 hours, French butter", "₹160"),
        ("Almond Croissant", "Filled with almond cream", "₹220"),
        ("Banana Bread", "Walnut + dark chocolate", "₹180"),
        ("Lemon Tart", "Buttery shell, sharp lemon curd", "₹240"),
        ("Tiramisu Cup", "Made with our own espresso", "₹260"),
    ]))

    flow.append(Paragraph("Plates", S["h3"]))
    flow.append(menu_table([
        ("Avocado Toast", "Sourdough, smashed avo, chilli oil", "₹320"),
        ("Mushroom Toast", "Garlic mushrooms, ricotta, thyme", "₹340"),
        ("Veg Quiche", "Spinach & cheddar, side salad", "₹360"),
        ("Paneer Pesto Sandwich", "Grilled, basil pesto, on focaccia", "₹320"),
        ("Brewline Bowl", "Quinoa, hummus, roast veg, feta", "₹420"),
    ]))

    flow.append(PageBreak())

    # ---- Policies / FAQs ----
    flow.append(Paragraph("Policies & frequently asked questions", S["h2"]))

    flow.append(Paragraph("Wifi & laptops", S["h3"]))
    flow.append(Paragraph(
        "Wifi is free for all customers. Network: <b>Brewline-Guest</b>, password printed on the receipt. "
        "Laptops are welcome at all tables except the two window seats during weekend brunch (12 pm – 3 pm).",
        S["body"]))

    flow.append(Paragraph("Reservations", S["h3"]))
    flow.append(Paragraph(
        "We take reservations for groups of 4 or more, by phone or email at least 4 hours in advance. "
        "Walk-ins are always welcome for smaller groups.", S["body"]))

    flow.append(Paragraph("Payments", S["h3"]))
    flow.append(Paragraph(
        "We accept cash, all major cards, UPI (GPay/PhonePe/Paytm), and meal cards (Sodexo, Zeta). "
        "We do not add a service charge; tips are appreciated and shared with all staff.", S["body"]))

    flow.append(Paragraph("Allergens & dietary", S["h3"]))
    flow.append(Paragraph(
        "All food is prepared in a shared kitchen that handles dairy, gluten, and nuts. "
        "Vegan options: oat or almond milk in any drink (+₹20), avocado toast without feta, Brewline Bowl without feta. "
        "Gluten-free bread is available on request for an extra ₹40.", S["body"]))

    flow.append(Paragraph("Pets", S["h3"]))
    flow.append(Paragraph(
        "Well-behaved dogs are welcome on the outdoor patio. Water bowls available — just ask.",
        S["body"]))

    flow.append(Paragraph("Events & private hire", S["h3"]))
    flow.append(Paragraph(
        "The upstairs room (seats 18) can be booked for workshops, book clubs, and small events on weekday evenings. "
        "Email hello@brewline.cafe for the rate card.", S["body"]))

    flow.append(Paragraph("Delivery & takeaway", S["h3"]))
    flow.append(Paragraph(
        "We are on Swiggy and Zomato, and you can call us directly for pickup. "
        "Bring your own keep-cup and get ₹15 off any drink.", S["body"]))

    flow.append(Paragraph("Beans for sale", S["h3"]))
    flow.append(Paragraph(
        "We sell our roasted beans at the counter: 250 g pouch for ₹650 (Ethiopia Guji) or ₹550 (Coorg Estate). "
        "Whole bean or ground to your brew method, free of charge.", S["body"]))

    doc.build(flow)
    print(f"Wrote {OUT}")


S = styles()
if __name__ == "__main__":
    build()
