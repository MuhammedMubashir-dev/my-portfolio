"""Build the one-page résumé in two variants from one content model.

    python scripts/build_tailored_resume.py            # general résumé, apply anywhere
    python scripts/build_tailored_resume.py kulfi      # tailored to Kulfi's Software Engineer I role

Produces a DOCX (python-docx) and a PDF (reportlab) that carry identical text.
"""
import sys
from html import escape
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib.colors import HexColor, black
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer

from build_resume import add_hyperlink

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "resume"
OUT.mkdir(parents=True, exist_ok=True)

NAME = "MUHAMMED MUBASHIR K"

VARIANTS = {
    "general": {
        "stem": "Muhammed-Mubashir-Resume",
        "headline": "Junior Full Stack Developer  |  Flutter, React Native, Next.js, Node.js",
        "location": "Malappuram, Kerala, India (open to remote and relocation)",
        "summary": (
            "Junior full stack developer with six production apps shipped at ENKE Consulting since April 2026 and "
            "154 merged pull requests across Flutter, React Native, and Next.js codebases. Flutter is my main stack: "
            "point-of-sale, delivery, and customer ordering apps with payments, bilingual interfaces, and regression "
            "tests. I also build the other layers, with Next.js storefronts at work and a Node.js, Express, and "
            "PostgreSQL backend for my own marketplace project, and I ship complete flows with the loading, empty, "
            "error, and retry states handled."
        ),
    },
    "kulfi": {
        "stem": "Muhammed-Mubashir-Resume-Kulfi",
        "headline": "Junior Full Stack Developer  |  Flutter, React Native, Node.js",
        "location": "Malappuram, Kerala, India (open to relocating to Bengaluru)",
        "summary": (
            "Application developer who ships product features end to end. At ENKE Consulting I have worked on "
            "six production apps since April 2026, with 118 merged pull requests across Flutter, React Native, and "
            "Next.js codebases. Outside work I built a three-app laundry marketplace from the Flutter clients to the "
            "Express and PostgreSQL API. I handle the loading, empty, error, and retry states, write regression "
            "tests before handoff, and use Claude Code and Codex with every line reviewed before it ships."
        ),
    },
}

CONTACT_LINKS = [
    ("+91 8089433955", "tel:+918089433955"),
    ("muhammedmubashir720@gmail.com", "mailto:muhammedmubashir720@gmail.com"),
]
LINKS = [
    ("Portfolio", "https://muhammed-mubashir-portfolio.netlify.app"),
    ("GitHub", "https://github.com/MuhammedMubashir-dev"),
    ("LinkedIn", "https://www.linkedin.com/in/muhammed-mubashir-k"),
]

# Each project: (title line, [bullets], optional (label, url) link)
SHIPPED = [
    (
        "EPOSMOB  |  Flutter point of sale  |  105 merged PRs since July 2026",
        [
            "Refactored 25+ list and report screens onto one shared listing UI with validated Excel export "
            "that fetches every page and rejects duplicate or incomplete results.",
            "More than halved client-reported restaurant order lag (7-8 s to 2-4 s per action) by removing fixed "
            "waits and duplicate order-list downloads; built Day Close with cash-denomination validation and "
            "bilingual English/Arabic receipts and PDF invoices.",
        ],
        ("EPOSMOB case study", "https://muhammed-mubashir-portfolio.netlify.app/#project-5"),
    ),
    (
        "Ganvin Customer and Executive  |  Flutter delivery apps",
        [
            "Integrated Razorpay checkout with correct confirmation states, plus optional and mandatory "
            "update prompts and a maintenance mode; cut order-history API calls from six to two by reusing responses.",
            "Integrated Meta App Events for ad attribution on Android and iOS, firing purchase events only after "
            "server-confirmed payment; traced missing orders to a server timezone mismatch with the backend team.",
        ],
        ("Ganvin case study", "https://muhammed-mubashir-portfolio.netlify.app/#project-6"),
    ),
    (
        "Connect App  |  React Native, Kotlin, Swift",
        [
            "Implemented LinkedIn sign-in with PKCE and native modules on Android and iOS, kept deferred deep links "
            "alive through app startup, and added authentication regression tests.",
        ],
        None,
    ),
    (
        "CloudPOS and Juice World  |  Next.js storefronts",
        [
            "Integrated three payment gateways (Stripe, Razorpay, and Tap hosted checkout with pay-again recovery) "
            "across eleven theme packs; built a QR table menu and closed a cross-site login vulnerability.",
        ],
        None,
    ),
]

PERSONAL = [
    (
        "Laundry pickup and delivery marketplace  |  Flutter, Express, PostgreSQL  |  2026, private repos, demo on request",
        [
            "Three Flutter apps (customer, rider, shop) in one Dart workspace sharing a core package: dio client with "
            "rotating refresh tokens, Socket.io live tracking, OTP login, and Firebase push wired behind config.",
            "Express 5 API on PostgreSQL with PostGIS nearby-shop search, pickup slots, rider assignment, and an "
            "end-to-end order-flow test; React and Vite admin panel for shops, riders, and orders.",
        ],
        None,
    ),
    (
        "StockFlow  |  Offline-first Flutter inventory app  |  public, GitHub Actions CI, Android release",
        [
            "Riverpod state with repository, domain, and presentation layers; responsive Material 3 for phone, "
            "tablet, and web; English/Arabic RTL; light and dark themes; widget tests on the dashboard flow.",
        ],
        ("github.com/MuhammedMubashir-dev/stockflow-flutter", "https://github.com/MuhammedMubashir-dev/stockflow-flutter"),
    ),
    (
        "Next.js e-commerce store  |  live on Vercel",
        [
            "App Router storefront with ISR, Algolia typo-tolerant search, category filters, persistent cart and "
            "checkout, and React Hook Form with Zod validation.",
        ],
        ("nextjs-ecommerce-amber.vercel.app", "https://nextjs-ecommerce-amber.vercel.app/"),
    ),
]

SKILLS = [
    ("Mobile", "Flutter, Dart, Provider, Riverpod, React Native, TypeScript, Android and iOS releases"),
    ("Web", "React, Next.js, Tailwind CSS, ISR, SEO"),
    ("Backend and data", "Node.js, Express, PostgreSQL and PostGIS, REST APIs, JWT, Socket.io, Firebase"),
    ("Practice", "Unit, widget, and regression tests; GitHub Actions CI; Postman; Git; AI-assisted development with Claude Code and Codex, every change reviewed"),
]

EXPERIENCE = [
    (
        "ENKE Consulting Services LLP, Kerala  |  Apr 2026 - Present",
        [
            "Junior Full Stack Developer (Jul 2026 - Present, permanent from Oct 2026): feature development across POS, delivery, and "
            "commerce products; API contracts agreed with backend developers before building screens.",
            "Full Stack Developer Trainee (Apr - Jul 2026): Flutter interfaces and REST integration for pickup and "
            "delivery workflows; shared React and Next.js storefront components. Promoted after three months.",
        ],
    ),
]

EDUCATION = (
    "Bachelor of Computer Applications  |  2023 - 2026",
    "Priyadarshini Arts and Science College, Melmuri, Malappuram  |  University of Calicut",
)

SHIPPED_HEADING = "Shipped at ENKE Consulting (production, since April 2026)"
PERSONAL_HEADING = "Personal projects (built end to end)"


# ----------------------------------------------------------------------------- DOCX
def build_docx(path, v):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    sec.top_margin = sec.bottom_margin = Inches(0.4)
    sec.left_margin = sec.right_margin = Inches(0.55)
    for name in ["Normal", "Title", "Heading 1", "List Bullet"]:
        st = doc.styles[name]
        st.font.name = "Calibri"
        st.font.size = Pt(9.1)
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.space_after = Pt(1.2)
        st.paragraph_format.line_spacing = 1.0
    doc.styles["Title"].font.size = Pt(18)
    doc.styles["Title"].font.bold = True
    doc.styles["Heading 1"].font.size = Pt(10)
    doc.styles["Heading 1"].font.bold = True
    doc.styles["Heading 1"].paragraph_format.space_before = Pt(5)
    doc.styles["Heading 1"].paragraph_format.keep_with_next = True

    def para(text, bold=False):
        p = doc.add_paragraph()
        p.add_run(text).bold = bold
        return p

    def bullet(text):
        p = doc.add_paragraph(text, style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.14)
        p.paragraph_format.first_line_indent = Inches(-0.14)
        return p

    def heading(text):
        return doc.add_paragraph(text, style="Heading 1")

    def project(title, bullets, link):
        para(title, True)
        for b in bullets:
            bullet(b)
        if link:
            p = doc.add_paragraph()
            add_hyperlink(p, link[0], link[1], size=9.5)

    doc.add_paragraph(NAME, style="Title")
    para(v["headline"], True)
    p = doc.add_paragraph()
    p.add_run(v["location"])
    for text, url in CONTACT_LINKS:
        p.add_run("  |  ")
        add_hyperlink(p, text, url, size=9.5)
    p = doc.add_paragraph()
    for i, (label, url) in enumerate(LINKS):
        if i:
            p.add_run("  |  ")
        add_hyperlink(p, label, url, size=9.5)

    heading("Summary")
    para(v["summary"])
    heading(SHIPPED_HEADING)
    for title, bullets, link in SHIPPED:
        project(title, bullets, link)
    heading(PERSONAL_HEADING)
    for title, bullets, link in PERSONAL:
        project(title, bullets, link)
    heading("Skills")
    for label, value in SKILLS:
        p = doc.add_paragraph()
        p.add_run(label + ": ").bold = True
        p.add_run(value)
    heading("Experience")
    for title, bullets in EXPERIENCE:
        para(title, True)
        for b in bullets:
            bullet(b)
    heading("Education")
    para(EDUCATION[0], True)
    para(EDUCATION[1])

    doc.core_properties.title = "Muhammed Mubashir K Resume"
    doc.core_properties.author = "Muhammed Mubashir K"
    for element in [doc.styles.element, doc.element]:
        for border in element.xpath(".//w:pBdr"):
            border.getparent().remove(border)
    doc.save(path)


# ------------------------------------------------------------------------------ PDF
LINK = HexColor("#1a4fa3")


def pdf_styles():
    base = dict(fontName="Helvetica", fontSize=9.2, leading=11.1, textColor=black)
    return {
        "name": ParagraphStyle("name", fontName="Helvetica-Bold", fontSize=18, leading=20, alignment=TA_CENTER, spaceAfter=1),
        "headline": ParagraphStyle("headline", fontName="Helvetica-Bold", fontSize=9.8, leading=12, alignment=TA_CENTER, spaceAfter=1),
        "contact": ParagraphStyle("contact", alignment=TA_CENTER, spaceAfter=1, **base),
        "h": ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=10, leading=12, spaceBefore=5.5, spaceAfter=1.5, textColor=black),
        "p": ParagraphStyle("p", spaceAfter=2, **base),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=9.2, leading=11.1, spaceBefore=2.5, spaceAfter=0.5, textColor=black),
        "b": ParagraphStyle("b", leftIndent=11, bulletIndent=2, spaceAfter=1.5, **base),
        "link": ParagraphStyle("link", spaceAfter=2, textColor=LINK, **{k: v for k, v in base.items() if k != "textColor"}),
    }


def a(text, url):
    return f'<link href="{escape(url)}" color="#1a4fa3">{escape(text)}</link>'


def build_pdf(path, v):
    s = pdf_styles()
    doc = SimpleDocTemplate(
        str(path), pagesize=A4, leftMargin=0.6 * inch, rightMargin=0.6 * inch,
        topMargin=0.45 * inch, bottomMargin=0.45 * inch,
        title="Muhammed Mubashir K Resume", author="Muhammed Mubashir K",
    )
    contact = "  |  ".join([escape(v["location"])] + [a(t, u) for t, u in CONTACT_LINKS])
    story = [
        Paragraph(escape(NAME), s["name"]),
        Paragraph(escape(v["headline"]), s["headline"]),
        Paragraph(contact, s["contact"]),
        Paragraph("  |  ".join(a(t, u) for t, u in LINKS), s["contact"]),
        Spacer(1, 2),
        Paragraph("Summary", s["h"]),
        Paragraph(escape(v["summary"]), s["p"]),
    ]

    def project(title, bullets, link):
        block = [Paragraph(escape(title), s["title"])]
        block += [Paragraph(escape(b), s["b"], bulletText="•") for b in bullets]
        if link:
            block.append(Paragraph(a(link[0], link[1]), s["link"]))
        return KeepTogether(block)

    story.append(Paragraph(SHIPPED_HEADING, s["h"]))
    story += [project(*item) for item in SHIPPED]
    story.append(Paragraph(PERSONAL_HEADING, s["h"]))
    story += [project(*item) for item in PERSONAL]
    story.append(Paragraph("Skills", s["h"]))
    story += [Paragraph(f"<b>{escape(label)}:</b> {escape(value)}", s["p"]) for label, value in SKILLS]
    story.append(Paragraph("Experience", s["h"]))
    for title, bullets in EXPERIENCE:
        story.append(KeepTogether([Paragraph(escape(title), s["title"])] + [Paragraph(escape(b), s["b"], bulletText="•") for b in bullets]))
    story.append(Paragraph("Education", s["h"]))
    story.append(Paragraph(escape(EDUCATION[0]), s["title"]))
    story.append(Paragraph(escape(EDUCATION[1]), s["p"]))
    doc.build(story)
    return doc.page


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "general"
    if key not in VARIANTS:
        sys.exit(f"unknown variant {key!r}; choose from {', '.join(VARIANTS)}")
    v = VARIANTS[key]
    docx_path = OUT / f"{v['stem']}.docx"
    pdf_path = OUT / f"{v['stem']}.pdf"
    build_docx(docx_path, v)
    pages = build_pdf(pdf_path, v)
    print(docx_path)
    print(pdf_path, "pages:", pages)
