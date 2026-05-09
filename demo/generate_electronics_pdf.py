"""Generate voltkart_electronics.pdf — knowledge base for the chatbot.

Run:
    pip install reportlab
    python demo/generate_electronics_pdf.py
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

OUT = Path(__file__).parent / "voltkart_electronics.pdf"

ACCENT = colors.HexColor("#7c5cff")
ACCENT2 = colors.HexColor("#1f9d8a")
INK = colors.HexColor("#0f172a")
MUTED = colors.HexColor("#475569")
LINE = colors.HexColor("#cbd5e1")


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=28, leading=32, textColor=ACCENT, spaceAfter=4, alignment=TA_LEFT,
        ),
        "subtitle": ParagraphStyle(
            "subtitle", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=12, textColor=MUTED, spaceAfter=18,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=15, textColor=ACCENT, spaceBefore=14, spaceAfter=8,
        ),
        "h3": ParagraphStyle(
            "h3", parent=base["Heading3"], fontName="Helvetica-Bold",
            fontSize=12, textColor=INK, spaceBefore=10, spaceAfter=4,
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


def kv_table(rows):
    t = Table(rows, colWidths=[5.5 * cm, 9.5 * cm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10.5),
        ("TEXTCOLOR", (0, 0), (0, -1), ACCENT2),
        ("TEXTCOLOR", (1, 0), (1, -1), INK),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
    ]))
    return t


def product_table(rows):
    """rows = list of (name, desc, price)"""
    data = [[Paragraph(f"<b>{n}</b><br/><font size=8 color='#475569'>{d}</font>", S["body"]),
             Paragraph(f"<b>{p}</b>", S["body"])] for (n, d, p) in rows]
    t = Table(data, colWidths=[12 * cm, 3 * cm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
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
        title="Voltkart Electronics — Knowledge Base",
    )
    flow = []

    flow.append(Paragraph("Voltkart Electronics", S["title"]))
    flow.append(Paragraph("Information pack — for the website chatbot.", S["subtitle"]))

    # ---- About ----
    flow.append(Paragraph("About Voltkart", S["h2"]))
    flow.append(Paragraph(
        "Voltkart is an online electronics store based in Bengaluru, India, founded in 2021. "
        "We sell laptops, smartphones, audio gear, smart-home devices, wearables, cameras, "
        "kitchen appliances, and accessories — all sourced directly from brands or "
        "authorised distributors. Every product is tested in-house before listing, and ships "
        "with an official invoice for warranty claims.", S["body"]))
    flow.append(Paragraph(
        "Our promise: honest prices, real-human support, and a no-questions-asked 7-day return window.",
        S["body"]))

    # ---- Quick facts ----
    flow.append(Paragraph("Quick facts", S["h2"]))
    flow.append(kv_table([
        ["Founded", "2021"],
        ["Headquarters", "Bengaluru, Karnataka"],
        ["Fulfilment centres", "Bengaluru · Mumbai · Delhi"],
        ["Free shipping", "On orders above ₹999"],
        ["Standard delivery", "Metro: 1–2 days · Rest of India: 3–5 days"],
        ["Returns", "7 days, full refund, no questions asked"],
        ["Warranty", "Brand warranty + 1-year Voltkart extended on most products"],
        ["Support hours", "9 am – 9 pm IST, daily"],
        ["Contact", "support@voltkart.in · +91 80 4567 8910"],
        ["Office", "21, HSR Layout Sector 4, Bengaluru 560102"],
    ]))

    # ---- Categories ----
    flow.append(Paragraph("Categories we sell", S["h2"]))
    flow.append(Paragraph(
        "Laptops &amp; PCs · Smartphones · Audio (headphones, earbuds, speakers) · "
        "Smart Home (lighting, plugs, sensors) · Wearables (smartwatches, fitness bands) · "
        "Cameras &amp; lenses · Kitchen appliances · Accessories (chargers, cables, bags).",
        S["body"]))

    flow.append(PageBreak())

    # ---- Top products ----
    flow.append(Paragraph("Top products (current pricing)", S["h2"]))
    flow.append(Paragraph(
        "All prices in INR, inclusive of GST. Subject to change — check the website for the latest deal.",
        S["muted"]))

    flow.append(Paragraph("Laptops & PCs", S["h3"]))
    flow.append(product_table([
        ("Voltkart Stratos 14",
         "14\" 2.8K OLED, Intel Core Ultra 7, 16 GB RAM, 1 TB SSD. 2-yr warranty.",
         "₹89,990"),
        ("Voltkart Forge Mini PC",
         "Ryzen 7, 32 GB DDR5, 1 TB NVMe, Wi-Fi 6E, HDMI + 2x DP. 2-yr warranty.",
         "₹64,499"),
    ]))

    flow.append(Paragraph("Smartphones", S["h3"]))
    flow.append(product_table([
        ("Volt X5 5G (8/128 GB)",
         "6.6\" 120Hz AMOLED, 50MP Sony sensor, 5000mAh, 67W charging.",
         "₹16,999"),
    ]))

    flow.append(Paragraph("Audio", S["h3"]))
    flow.append(product_table([
        ("SoundOrb Pro (TWS earbuds)",
         "ANC, 32-hour total battery, IPX5, Bluetooth 5.3. Includes case.",
         "₹6,499"),
    ]))

    flow.append(Paragraph("Smart Home", S["h3"]))
    flow.append(product_table([
        ("NestGlow Smart Bulb (4-pack)",
         "9W RGB+CCT, app + voice control (Alexa/Google), Matter compatible.",
         "₹1,799"),
    ]))

    flow.append(Paragraph("Wearables", S["h3"]))
    flow.append(product_table([
        ("PulseFit S3 Smartwatch",
         "1.78\" AMOLED, SpO2, GPS, 14-day battery. 5 ATM water resistance.",
         "₹4,299"),
    ]))

    flow.append(Paragraph("Cameras", S["h3"]))
    flow.append(product_table([
        ("FrameOne Mirrorless Camera",
         "24MP APS-C, 4K30 video, 3-axis stabilisation, includes 18-55mm kit lens.",
         "₹52,990"),
    ]))

    flow.append(Paragraph("Kitchen", S["h3"]))
    flow.append(product_table([
        ("BrewMatic Espresso Maker",
         "15-bar pump, milk frother, 1.2L removable tank, stainless steel body.",
         "₹12,499"),
    ]))

    flow.append(Paragraph("Accessories", S["h3"]))
    flow.append(product_table([
        ("SwiftCharge 65W GaN Charger",
         "3 ports (2x USB-C + 1x USB-A), foldable pins, charges laptops &amp; phones.",
         "₹2,199"),
    ]))

    flow.append(PageBreak())

    # ---- Policies ----
    flow.append(Paragraph("Policies", S["h2"]))

    flow.append(Paragraph("Shipping", S["h3"]))
    flow.append(Paragraph(
        "We ship pan-India via Bluedart, Delhivery, and India Post. Orders above ₹999 ship free; "
        "below that, a flat ₹49 fee applies. Metro delivery (Bengaluru, Mumbai, Delhi, Hyderabad, "
        "Chennai, Pune, Kolkata, Ahmedabad) is 1–2 business days. Rest of India: 3–5 business days. "
        "Same-day delivery is available in Bengaluru on orders placed before 11 am for an extra ₹99.",
        S["body"]))

    flow.append(Paragraph("Returns &amp; refunds", S["h3"]))
    flow.append(Paragraph(
        "Any product can be returned within 7 days of delivery for a full refund — no questions asked. "
        "Items must be in original packaging with all accessories. Initiate the return from your "
        "order page or email support@voltkart.in. We arrange free reverse pickup. Refunds are "
        "credited to the original payment method within 5–7 business days of receiving the product.",
        S["body"]))

    flow.append(Paragraph("Warranty", S["h3"]))
    flow.append(Paragraph(
        "All products come with the manufacturer's standard warranty as per brand terms. On most "
        "Voltkart-branded and select partner products, we add a 1-year Voltkart extended warranty "
        "free of charge. Claims can be submitted from the order page; we co-ordinate with the brand "
        "service centre or repair in-house if eligible.", S["body"]))

    flow.append(Paragraph("Payment options", S["h3"]))
    flow.append(Paragraph(
        "We accept all major credit/debit cards, UPI (GPay, PhonePe, Paytm), net banking, and "
        "cash-on-delivery up to ₹15,000. No-cost EMI is available on HDFC, ICICI, Axis, and SBI "
        "credit cards for orders above ₹3,000.", S["body"]))

    flow.append(Paragraph("EMI &amp; financing", S["h3"]))
    flow.append(Paragraph(
        "No-cost EMI plans of 3, 6, 9, and 12 months are available on eligible cards. Bajaj Finserv "
        "EMI is supported for orders above ₹6,000. Processing fees, if any, are clearly shown at checkout.",
        S["body"]))

    flow.append(Paragraph("Bulk &amp; corporate orders", S["h3"]))
    flow.append(Paragraph(
        "For orders of 10+ units (laptops, smart bulbs, etc.), email business@voltkart.in. We offer "
        "GST invoicing, custom delivery windows, and bulk pricing.", S["body"]))

    flow.append(Paragraph("Genuine products guarantee", S["h3"]))
    flow.append(Paragraph(
        "Every product is sourced from the brand or its authorised distributor. We provide an "
        "official invoice with the serial/IMEI number for all warranty claims. If a product is "
        "ever found to be counterfeit, we refund 200% of the purchase price.", S["body"]))

    flow.append(Paragraph("Support", S["h3"]))
    flow.append(Paragraph(
        "Live chat &amp; phone support: 9 am – 9 pm IST, every day including Sundays and holidays. "
        "Email tickets are answered within 4 hours during support hours. "
        "Phone: +91 80 4567 8910 · Email: support@voltkart.in.", S["body"]))

    doc.build(flow)
    print(f"Wrote {OUT}")


S = styles()
if __name__ == "__main__":
    build()
