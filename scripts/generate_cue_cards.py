"""
Generates printable Shark Tank stage cue cards (Hamza & Lotfe color-coded Navy/Teal):
  deliverables/Sada_Printable_Cue_Cards.docx
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
DELIVERABLES_DIR = ROOT_DIR / "deliverables"
OUTPUT_DOCX = DELIVERABLES_DIR / "Sada_Printable_Cue_Cards.docx"

NAVY_HEX = "0F2A44"
TEAL_HEX = "0EA5A4"
SOFT_NAVY_HEX = "EDF2F7"
SOFT_TEAL_HEX = "EEF8F8"
SLATE_HEX = "475569"

NAVY_RGB = RGBColor(15, 42, 68)
TEAL_RGB = RGBColor(14, 165, 164)
SLATE_RGB = RGBColor(71, 85, 105)
WHITE_RGB = RGBColor(255, 255, 255)


def set_cell_shading(cell, color_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=110, bottom=110, left=160, right=160) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_cue_card(
    doc: Document,
    speaker: str,
    header_hex: str,
    body_hex: str,
    slide_label: str,
    timing: str,
    bullets: list[str],
    stage_cue: str,
) -> None:
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.9)

    # Header row
    hdr_cell = tbl.cell(0, 0)
    hdr_cell.width = Inches(6.9)
    set_cell_shading(hdr_cell, header_hex)
    set_cell_margins(hdr_cell, top=90, bottom=90, left=160, right=160)
    p = hdr_cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r1 = p.add_run(f"{speaker}   |   {slide_label}   |   {timing}")
    r1.font.name = "Calibri"
    r1.font.size = Pt(12)
    r1.font.bold = True
    r1.font.color.rgb = WHITE_RGB

    # Body row
    body_cell = tbl.cell(1, 0)
    body_cell.width = Inches(6.9)
    set_cell_shading(body_cell, body_hex)
    set_cell_margins(body_cell, top=110, bottom=110, left=180, right=180)

    for idx, b in enumerate(bullets):
        bp = body_cell.paragraphs[0] if idx == 0 else body_cell.add_paragraph()
        bp.paragraph_format.space_before = Pt(0)
        bp.paragraph_format.space_after = Pt(4)
        rb = bp.add_run("• " + b)
        rb.font.name = "Calibri"
        rb.font.size = Pt(11)
        rb.font.color.rgb = NAVY_RGB

    cue_p = body_cell.add_paragraph()
    cue_p.paragraph_format.space_before = Pt(4)
    cue_p.paragraph_format.space_after = Pt(0)
    rc1 = cue_p.add_run("STAGE CUE: ")
    rc1.font.name = "Calibri"
    rc1.font.size = Pt(10.5)
    rc1.font.bold = True
    rc1.font.color.rgb = TEAL_RGB if header_hex == NAVY_HEX else NAVY_RGB
    rc2 = cue_p.add_run(stage_cue)
    rc2.font.name = "Calibri"
    rc2.font.size = Pt(10.5)
    rc2.font.italic = True
    rc2.font.color.rgb = SLATE_RGB

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(6)


def build_cue_cards() -> None:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.55)
        section.bottom_margin = Inches(0.55)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    # Title Banner
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_after = Pt(3)
    tr = title_p.add_run("Sada (صدى)  |  Printable Shark Tank Stage Cue Cards")
    tr.font.name = "Calibri"
    tr.font.size = Pt(18)
    tr.font.bold = True
    tr.font.color.rgb = NAVY_RGB

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_p.paragraph_format.space_after = Pt(12)
    sr = sub_p.add_run(
        "ENGL 202 (Nile University)  |  Navy = HAMZA (CEO / Patient on Stage)  |  Teal = LOTFE (CTO / Laptop Operator)"
    )
    sr.font.name = "Calibri"
    sr.font.size = Pt(10.5)
    sr.font.bold = True
    sr.font.color.rgb = TEAL_RGB

    # HAMZA CARDS (Deep Navy)
    h_sec = doc.add_paragraph()
    h_sec.paragraph_format.space_after = Pt(6)
    hr = h_sec.add_run("SECTION 1: HAMZA AHMED ISMAEL (CEO, ID 231002474) - DEEP NAVY CARDS")
    hr.font.name = "Calibri"
    hr.font.size = Pt(13)
    hr.font.bold = True
    hr.font.color.rgb = NAVY_RGB

    add_cue_card(
        doc,
        "HAMZA (CEO)",
        NAVY_HEX,
        SOFT_NAVY_HEX,
        "Slides 1 & 2: Hook + Ask",
        "0:00 - 0:45",
        [
            "Hook: Parent survives stroke or throat surgery, tries to speak, only a whisper comes out.",
            "Intro: Hamza & Lotfe, Nile University CS seniors. Sada (echo) = 100% software, 3 to 5 old WhatsApp notes.",
            "Big Ask: EGP 1.5M for 15% equity (EGP 10M post-money valuation).",
        ],
        "Slow, warm voice. Pause 2 full seconds after stating EGP 1.5M for 15%.",
    )

    add_cue_card(
        doc,
        "HAMZA (CEO)",
        NAVY_HEX,
        SOFT_NAVY_HEX,
        "Slide 3: Problem & Story",
        "0:45 - 1:45",
        [
            "Published studies estimate 150,000 to 210,000 new strokes/yr in Egypt.",
            "WHO Globocan 2024 estimates ~1,229 new laryngeal cancer cases/yr in Egypt.",
            "Today's options hurt: pen & paper, flat formal Arabic apps, buzzing mechanical neck devices.",
        ],
        "Nod to Lotfe to play before_robotic.mp3 (Key 1). Stay quiet while audio plays, then react warmly.",
    )

    add_cue_card(
        doc,
        "HAMZA (PATIENT ROLE)",
        NAVY_HEX,
        SOFT_NAVY_HEX,
        "Slide 5: Live Demo Role",
        "2:30 - 4:30",
        [
            "Lean gently toward the laptop mic when Lotfe clicks Record Whisper.",
            "Whisper softly: 'يا ابني أنا بحبك وما تخافش عليا'.",
            "Step back and stay COMPLETELY SILENT while your restored voice plays and during the Shark sentence test.",
        ],
        "Keep hands open and visible while silent so Sharks feel the contrast when your real voice plays.",
    )

    add_cue_card(
        doc,
        "HAMZA (CEO)",
        NAVY_HEX,
        SOFT_NAVY_HEX,
        "Slides 7 & 8: Brand, Trust & Business Model",
        "5:15 - 6:40",
        [
            "Brand: Sada = echo, 'Your Voice, Never Lost' / 'صوتك راجعلك'. Navy = clinical trust, Teal = warmth.",
            "Safety: Live consent (pre-surgery) or verified hospital/family approval (sudden loss) + invisible watermark.",
            "Pricing: B2B EGP 12,000/mo (20 seats, +350 extra) | B2C Active EGP 350/mo | Vault EGP 250/yr.",
            "Social Impact: Buy 5, Give 1 (donate 1 free public-hospital license via NGO/CSR partners).",
        ],
        "Count the 3 pricing tiers clearly on your fingers; smile on Buy 5, Give 1.",
    )

    add_cue_card(
        doc,
        "HAMZA (CEO)",
        NAVY_HEX,
        SOFT_NAVY_HEX,
        "Slides 11 & 12: Team & Close",
        "7:50 - 8:20",
        [
            "Hamza: CS full-stack + 3 years running a printing & school supplies shop in 6th of October City.",
            "Lotfe: CS team software projects + audio pipeline, backend, consent checks, cloud hosting.",
            "Planned advisors: Part-time ENT doctor & speech therapist during Cairo hospital pilots.",
            "Close: EGP 1.5M for 15% equity. Invite Shark questions.",
        ],
        "Make sweeping eye contact across all Sharks on the final line.",
    )

    doc.add_page_break()

    # LOTFE CARDS (Teal)
    l_sec = doc.add_paragraph()
    l_sec.paragraph_format.space_after = Pt(6)
    lr = l_sec.add_run("SECTION 2: LOTFE EISSAH (CTO, ID 231001631) - TEAL CARDS")
    lr.font.name = "Calibri"
    lr.font.size = Pt(13)
    lr.font.bold = True
    lr.font.color.rgb = TEAL_RGB

    add_cue_card(
        doc,
        "LOTFE (CTO)",
        TEAL_HEX,
        SOFT_TEAL_HEX,
        "Slide 4: Meet Sada (3 Modes)",
        "1:45 - 2:30",
        [
            "100% software on any regular phone. No extra hardware.",
            "Mode 1: Voice Vault (60s early recording or 3-5 old WhatsApp notes).",
            "Mode 2: Live Whisper Rescue (noise cleanup -> real Egyptian Arabic voice).",
            "Mode 3: Instant Speak, One-Tap Arabic Board & AI Smart Replies.",
        ],
        "Stand near laptop. Gesture smoothly across the 3 modes, then announce the live demo.",
    )

    add_cue_card(
        doc,
        "LOTFE (LAPTOP OPERATOR)",
        TEAL_HEX,
        SOFT_TEAL_HEX,
        "Slide 5: Live Software Demo Controls",
        "2:30 - 4:30",
        [
            "Alt+Tab to http://localhost:5173. Show Tab 1 (Voice Vault + Consent badge) briefly (20s).",
            "Tab 2 (Live Rescue): Click Play Robotic -> Record Whisper (Hamza whispers) -> Stop -> Restore My Real Voice.",
            "Tab 3 (Instant Speak): Tap 1 quick Arabic button + show AI Smart Reply ('تحب تشرب شاي ولا قهوة؟').",
            "Invite a Shark: 'Give us any sentence in Arabic or English!' Type it and click Speak.",
        ],
        "EMERGENCY SHORTCUTS: Ctrl+Shift+D = Offline Demo Mode | Key 1 = Before | Key 2 = After | Key 3 = Judge Greeting.",
    )

    add_cue_card(
        doc,
        "LOTFE (CTO)",
        TEAL_HEX,
        SOFT_TEAL_HEX,
        "Slide 6: Market Gap & Competitors",
        "4:30 - 5:15",
        [
            "Apple Personal Voice: No Arabic, needs 15 min reading BEFORE voice loss, iPhone-only.",
            "Electrolarynx: Bulky neck hardware, buzzing robotic sound, social stigma.",
            "Generic Arabic TTS: Stiff Modern Standard Arabic, does not sound like the patient.",
            "Sada: Native Egyptian Arabic, works after sudden loss via WhatsApp notes, any phone.",
        ],
        "Keep tone respectful toward Apple, then emphasize the Egyptian Arabic + sudden-loss gap.",
    )

    add_cue_card(
        doc,
        "LOTFE (CTO)",
        TEAL_HEX,
        SOFT_TEAL_HEX,
        "Slides 9 & 10: Financials, Funds & Roadmap",
        "6:40 - 7:50",
        [
            "Fixed OpEx: ~EGP 105K/mo | Variable AI cost: ~EGP 110/user (~125 w/ payment fee) at ~54 EGP/USD.",
            "Est. Margins: ~81% B2B, ~69% B2C active, ~86% Vault | Break-even: Month 14-15 (8 centers + 105 users or 11 centers).",
            "Revenue outlook: Y1 ~1.2M -> Y2 ~4.5M -> Y3 ~12.0M -> Y5 ~37.1M (120 centers MENA).",
            "Funds (1.5M): 40% Product/R&D (600K), 25% Marketing/Demos (375K), 20% Legal/Pilots (300K), 15% Cloud/Reserve (225K).",
            "Phase 2 Vision ONLY (not built now): camera eye-tracking and smart throat-patch sensors.",
        ],
        "Point cleanly to the chart totals. Clearly note Phase 2 hardware sensors are future vision only.",
    )

    # Quick Numbers Pocket Reference Box
    ref_p = doc.add_paragraph()
    ref_p.paragraph_format.space_before = Pt(4)
    ref_p.paragraph_format.space_after = Pt(4)
    rr = ref_p.add_run("POCKET CHEAT SHEET (BOTH FOUNDERS - Q&A NUMBERS)")
    rr.font.name = "Calibri"
    rr.font.size = Pt(12)
    rr.font.bold = True
    rr.font.color.rgb = NAVY_RGB

    add_cue_card(
        doc,
        "QUICK FACTS & SHORTCUTS",
        NAVY_HEX,
        SOFT_TEAL_HEX,
        "Q&A + Stage Recovery",
        "4:00 - 6:00 Q&A",
        [
            "Ask: EGP 1.5M / 15% (EGP 10M post-money)  |  Break-even: Month 14-15 (8 centers + 105 home OR 11 centers).",
            "OpEx: ~EGP 105K/mo (Sales 35K, Dev/Cloud 25K, Clinical 25K, Legal/Ops 20K)  |  AI COGS: ~EGP 110/mo (~125 w/ fee).",
            "Egypt context: 150K-210K est. strokes/yr; ~1,229 est. laryngeal cancer/yr (WHO Globocan 2024).",
            "Demo hotkeys: Ctrl+Shift+D (Live/Demo toggle)  |  1 (Robotic)  |  2 (Restored)  |  3 (Judge Greeting).",
        ],
        "If Wi-Fi fails: press Ctrl+Shift+D calmly and say 'Switching to our offline stage vault for clean playback.'",
    )

    doc.save(str(OUTPUT_DOCX))
    print(f"Generated printable cue cards: {OUTPUT_DOCX}")


if __name__ == "__main__":
    build_cue_cards()
