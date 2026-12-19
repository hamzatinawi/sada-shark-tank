"""
Builds the 12-slide widescreen (16:9) Shark Tank PowerPoint deck for Sada (صدى):
  deliverables/Sada_Shark_Tank_Deck.pptx

Every slide includes full humanized speaker notes (HAMZA vs LOTFE + exact timing).
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
DELIVERABLES_DIR = ROOT_DIR / "deliverables"
OUTPUT_PPTX = DELIVERABLES_DIR / "Sada_Shark_Tank_Deck.pptx"

# Brand Palette
C_NAVY = RGBColor(15, 42, 68)       # #0F2A44
C_DARK = RGBColor(11, 27, 43)       # #0B1B2B
C_DARK_CARD = RGBColor(17, 38, 59)  # #11263B
C_TEAL = RGBColor(14, 165, 164)     # #0EA5A4
C_CYAN = RGBColor(34, 211, 238)     # #22D3EE
C_SOFT_TEAL = RGBColor(238, 248, 248)  # #EEF8F8
C_SLATE = RGBColor(71, 85, 105)     # #475569
C_MUTED = RGBColor(148, 163, 184)   # #94A3B8
C_BORDER = RGBColor(203, 213, 225)  # #CBD5E1
C_LIGHT_BG = RGBColor(248, 250, 252)
C_WHITE = RGBColor(255, 255, 255)

FONT_MAIN = "Calibri"


def set_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text.strip()


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    border_color: RGBColor | None = None,
    border_pt: float = 1.0,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if rounded:
        shape.adjustments[0] = 0.08
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    return shape


def add_text(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    size: int = 18,
    color: RGBColor = C_NAVY,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    font_name: str = FONT_MAIN,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[str],
    size: int = 16,
    color: RGBColor = C_SLATE,
    space_after: int = 10,
    bold_prefix: bool = False,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if bold_prefix and ":" in item:
            prefix, rest = item.split(":", 1)
            r1 = p.add_run()
            r1.text = "• " + prefix + ":"
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = C_NAVY if color == C_SLATE else color
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_MAIN
            r2.font.size = Pt(size)
            r2.font.bold = False
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = FONT_MAIN
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def add_header(slide, title: str, kicker: str, slide_num: int, dark: bool = False) -> None:
    if dark:
        add_rect(slide, 0, 0, 13.333, 0.12, C_TEAL)
        add_text(slide, 0.65, 0.32, 8.5, 0.35, kicker.upper(), size=11, color=C_CYAN, bold=True)
        add_text(slide, 0.65, 0.62, 11.2, 0.65, title, size=30, color=C_WHITE, bold=True)
        add_text(
            slide,
            11.7,
            7.02,
            1.1,
            0.32,
            f"Sada | {slide_num}/12",
            size=10,
            color=C_MUTED,
            align=PP_ALIGN.RIGHT,
        )
    else:
        add_rect(slide, 0, 0, 13.333, 0.12, C_NAVY)
        add_rect(slide, 0, 0.12, 3.2, 0.05, C_TEAL)
        add_text(slide, 0.65, 0.30, 8.5, 0.32, kicker.upper(), size=11, color=C_TEAL, bold=True)
        add_text(slide, 0.65, 0.58, 11.0, 0.65, title, size=29, color=C_NAVY, bold=True)
        # Subtle divider line
        add_rect(slide, 0.65, 1.24, 12.03, 0.02, C_BORDER)
        # Footer
        add_text(
            slide,
            0.65,
            7.05,
            6.0,
            0.30,
            "Sada (صدى)  |  Your Voice, Never Lost  |  ENGL 202 Shark Tank",
            size=10,
            color=C_MUTED,
        )
        add_text(
            slide,
            11.5,
            7.05,
            1.18,
            0.30,
            f"{slide_num} / 12",
            size=10,
            color=C_SLATE,
            bold=True,
            align=PP_ALIGN.RIGHT,
        )


def build_deck() -> None:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    logo_path = ASSETS_DIR / "sada_logo.png"
    uof_path = ASSETS_DIR / "use_of_funds.png"
    rev_path = ASSETS_DIR / "revenue_chart.png"
    sol_path = ASSETS_DIR / "solution_visual.png"

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_bg(s1, C_DARK)
    add_rect(s1, 0, 0, 13.333, 0.14, C_TEAL)
    add_rect(s1, 0, 7.36, 13.333, 0.14, C_NAVY)

    # Decorative right accent panel
    add_rect(s1, 8.9, 0.9, 3.8, 5.7, C_NAVY, border_color=C_TEAL, border_pt=1.5, rounded=True)
    if logo_path.exists():
        s1.shapes.add_picture(str(logo_path), Inches(9.55), Inches(1.55), width=Inches(2.5))
    add_text(
        s1, 9.1, 4.30, 3.4, 0.55, "صوتك راجعلك", size=26, color=C_CYAN, bold=True, align=PP_ALIGN.CENTER
    )
    add_text(
        s1,
        9.1,
        4.95,
        3.4,
        1.1,
        "100% Software Voice Restoration\nBuilt for Egyptian Arabic",
        size=14,
        color=C_SOFT_TEAL,
        align=PP_ALIGN.CENTER,
    )

    add_text(s1, 0.85, 1.15, 7.5, 0.45, "ENGL 202 SHARK TANK PITCH  |  NILE UNIVERSITY", size=13, color=C_CYAN, bold=True)
    add_text(s1, 0.85, 1.75, 7.8, 1.15, "Sada  |  صدى", size=54, color=C_WHITE, bold=True)
    add_text(s1, 0.85, 2.95, 7.6, 0.65, "Your Voice, Never Lost", size=28, color=C_SOFT_TEAL, bold=False)

    # 3 Keywords pill bar
    add_rect(s1, 0.85, 3.90, 6.9, 0.72, C_DARK_CARD, border_color=C_TEAL, border_pt=1.2, rounded=True)
    add_text(
        s1,
        0.95,
        4.04,
        6.7,
        0.48,
        "Human   •   Instant   •   Arabic-First",
        size=20,
        color=C_CYAN,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    # Founders
    add_text(
        s1,
        0.85,
        5.15,
        7.5,
        1.3,
        "Hamza Ahmed Ismael  (Co-Founder & CEO  |  ID: 231002474)\n"
        "Lotfe Eissah  (Co-Founder & CTO  |  ID: 231001631)\n"
        "Communication and Presentation Skills  |  Nile University, Egypt",
        size=15,
        color=C_MUTED,
    )

    set_notes(
        s1,
        """[TITLE SLIDE - PRE-START]
SPEAKERS: Hamza (left of screen) & Lotfe (next to laptop).
SETUP CHECK:
- Make sure laptop speaker volume is tested and loud enough for the room.
- Open http://localhost:5173 in a browser tab behind PowerPoint (Alt+Tab ready).
- Keep Ctrl+Shift+D in mind as your instant offline demo switch if Wi-Fi drops.
- Stand tall, smile warmly, make eye contact with the Sharks before clicking to Slide 2.""",
    )

    # =========================================================================
    # SLIDE 2: THE HOOK & THE ASK (0:00 to 0:45)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_bg(s2, C_LIGHT_BG)
    add_header(s2, "Imagine Losing Your Voice Overnight", "The Hook & The Ask", 2)

    # Big emotional hook box
    add_rect(s2, 0.65, 1.55, 7.2, 5.1, C_NAVY, rounded=True)
    add_text(s2, 1.05, 1.95, 6.4, 0.45, "THE HUMAN MOMENT", size=12, color=C_CYAN, bold=True)
    add_text(
        s2,
        1.05,
        2.50,
        6.4,
        1.9,
        "Your parent survives a stroke or throat surgery.\nThey want to say one simple sentence to you,\nand only a faint whisper comes out.",
        size=24,
        color=C_WHITE,
        bold=True,
    )
    add_text(
        s2,
        1.05,
        4.65,
        6.4,
        1.5,
        "Today we are bringing that real voice back using\n3 to 5 old WhatsApp voice notes on an everyday phone.\n100% software. Zero extra hardware.",
        size=17,
        color=C_SOFT_TEAL,
    )

    # Big Ask Card on right
    add_rect(s2, 8.15, 1.55, 4.53, 5.1, C_WHITE, border_color=C_TEAL, border_pt=2.5, rounded=True)
    add_text(s2, 8.45, 1.90, 3.93, 0.4, "PRE-SEED ASK", size=13, color=C_TEAL, bold=True, align=PP_ALIGN.CENTER)
    add_text(s2, 8.45, 2.45, 3.93, 0.85, "EGP 1.5M", size=46, color=C_NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_text(s2, 8.45, 3.35, 3.93, 0.55, "for 15% Equity", size=24, color=C_TEAL, bold=True, align=PP_ALIGN.CENTER)
    add_rect(s2, 8.95, 4.10, 2.93, 0.03, C_BORDER)
    add_text(
        s2,
        8.45,
        4.35,
        3.93,
        0.55,
        "EGP 10M Post-Money Valuation",
        size=16,
        color=C_NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        s2,
        8.45,
        5.05,
        3.93,
        1.2,
        "Funds 18 months of Arabic voice R&D,\nhospital pilots in Greater Cairo,\nand our first partner clinics.",
        size=14,
        color=C_SLATE,
        align=PP_ALIGN.CENTER,
    )

    set_notes(
        s2,
        """[SLIDE 2 | 0:00 to 0:45 | SPEAKER: HAMZA]
HAMZA (warm, calm pace, direct eye contact with the Sharks):
"Good afternoon, Sharks. Imagine waking up tomorrow after a stroke or throat surgery. Your mind is sharp. Your family is standing around your bed. You want to tell your son, 'I am okay, do not worry.' You open your mouth, and only a weak whisper comes out.

My name is Hamza, and this is my co-founder Lotfe. We are final-year computer science students at Nile University, and we built Sada, which means echo in Arabic.

Sada is a 100% software app that gives people who lose their voice their real Egyptian Arabic voice back, using just 3 to 5 old WhatsApp voice notes on any normal phone.

Today, we are asking for 1.5 million Egyptian pounds for 15% equity, valuing Sada at 10 million pounds post-money."

[CUE: Pause 2 seconds on the Ask so the numbers land. Click to Slide 3.]""",
    )

    # =========================================================================
    # SLIDE 3: THE PROBLEM & STORY (0:45 to 1:45)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_bg(s3, C_LIGHT_BG)
    add_header(s3, "Hundreds of Thousands Lose Their Voice Every Year", "The Problem in Egypt", 3)

    # Two big stat cards (hedged exact numbers)
    add_rect(s3, 0.65, 1.55, 5.85, 2.15, C_NAVY, rounded=True)
    add_text(s3, 0.95, 1.75, 5.25, 0.75, "150,000 - 210,000", size=38, color=C_CYAN, bold=True)
    add_text(
        s3,
        0.95,
        2.55,
        5.25,
        0.95,
        "Estimated new strokes every year in Egypt\n(Published Egyptian clinical studies; many survivors face speech loss)",
        size=14,
        color=C_SOFT_TEAL,
    )

    add_rect(s3, 6.83, 1.55, 5.85, 2.15, C_WHITE, border_color=C_NAVY, border_pt=2.0, rounded=True)
    add_text(s3, 7.13, 1.75, 5.25, 0.75, "~1,229 / year", size=38, color=C_NAVY, bold=True)
    add_text(
        s3,
        7.13,
        2.55,
        5.25,
        0.95,
        "Estimated new laryngeal cancer cases per year in Egypt\n(WHO Globocan 2024 data; surgery often removes the voice box)",
        size=14,
        color=C_SLATE,
    )

    # Three pain cards below
    pains = [
        ("Pen & Paper", "Slow, exhausting, and leaves patients isolated during family dinners or emergencies."),
        ("Robotic Phone Apps", "Generic flat voices in stiff formal Arabic that sound nothing like the person."),
        ("Mechanical Neck Devices", "Expensive hardware pressed on the throat with a loud buzzing sound people hate using in public."),
    ]
    for idx, (ptitle, pdesc) in enumerate(pains):
        x = 0.65 + idx * 4.10
        add_rect(s3, x, 4.00, 3.83, 2.05, C_WHITE, border_color=C_BORDER, border_pt=1.2, rounded=True)
        add_text(s3, x + 0.22, 4.18, 3.4, 0.42, ptitle, size=18, color=C_NAVY, bold=True)
        add_text(s3, x + 0.22, 4.65, 3.4, 1.2, pdesc, size=14, color=C_SLATE)

    # Audio cue strip
    add_rect(s3, 0.65, 6.22, 12.03, 0.62, C_SOFT_TEAL, border_color=C_TEAL, border_pt=1.2, rounded=True)
    add_text(
        s3,
        0.90,
        6.34,
        11.5,
        0.4,
        "AUDIO CUE: Listen to how robotic tools sound today  ->  Play 'before_robotic.mp3' (Key 1 in Sada App)",
        size=14,
        color=C_NAVY,
        bold=True,
    )

    set_notes(
        s3,
        """[SLIDE 3 | 0:45 to 1:45 | SPEAKER: HAMZA (Lotfe triggers audio cue)]
HAMZA:
"This is not a rare edge case. Published studies estimate between 150,000 and 210,000 new strokes in Egypt every single year, and a huge share of survivors struggle with speech. On top of that, WHO Globocan 2024 data estimates around 1,229 new laryngeal cancer cases each year in Egypt, where surgery often removes the vocal cords completely.

So what are their options right now?
First, pen and paper. Try arguing with your family or asking for water at 3 AM with a notepad.
Second, generic phone apps that speak in stiff, flat Modern Standard Arabic. Nobody talks to their kids like a news anchor.
Third, mechanical neck devices that buzz loudly against your throat. They are expensive, awkward, and many patients refuse to wear them outside the house.

Listen for three seconds to what a typical robotic voice sounds like."

[DEMO CUE: Lotfe plays before_robotic.mp3 cleanly. Hamza pauses and lets the robotic audio play out.]

HAMZA:
"That does not sound like a father talking to his son. People do not just want sound. They want their own voice back."
[Click to Slide 4.]""",
    )

    # =========================================================================
    # SLIDE 4: MEET SADA (1:45 to 2:30)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_bg(s4, C_LIGHT_BG)
    add_header(s4, "Meet Sada: Your Real Voice from Old WhatsApp Notes", "100% Software Solution", 4)

    # Three Mode Cards across top
    modes = [
        ("1. Voice Vault", "Save a 60-second recording early before surgery, or upload 3 to 5 old WhatsApp voice notes for sudden loss."),
        ("2. Live Whisper Rescue", "Clean background noise and turn faint whispers or robotic speech into the patient's real voice in near real time."),
        ("3. Instant Speak & Board", "Big one-tap Egyptian Arabic buttons, live typing, and AI Smart Replies for patients who cannot make sound at all."),
    ]
    for idx, (mtitle, mdesc) in enumerate(modes):
        x = 0.65 + idx * 4.10
        add_rect(s4, x, 1.48, 3.83, 1.95, C_NAVY if idx == 1 else C_WHITE, border_color=C_TEAL, border_pt=1.6, rounded=True)
        t_col = C_CYAN if idx == 1 else C_NAVY
        d_col = C_SOFT_TEAL if idx == 1 else C_SLATE
        add_text(s4, x + 0.22, 1.66, 3.4, 0.42, mtitle, size=18, color=t_col, bold=True)
        add_text(s4, x + 0.22, 2.12, 3.4, 1.2, mdesc, size=14, color=d_col)

    # Embedded solution_visual.png below
    if sol_path.exists():
        s4.shapes.add_picture(str(sol_path), Inches(1.25), Inches(3.60), width=Inches(10.8))

    set_notes(
        s4,
        """[SLIDE 4 | 1:45 to 2:30 | SPEAKER: LOTFE]
LOTFE (clear, confident, steady hand gestures pointing to the 3 modes):
"That is why we built Sada as a 100% software app that works on the phone already in every Egyptian pocket. No neck hardware, no special gadgets.

Almost every family in Egypt already has dozens of old WhatsApp voice notes sitting in their family group chat. Sada uses just 3 to 5 of those voice notes across three simple modes:

First, Voice Vault. If someone has an upcoming surgery, they record 60 seconds early. If voice loss happens suddenly, the family uploads old WhatsApp notes. We clean the noise and lock the voiceprint safely.

Second, Live Whisper Rescue. The patient whispers softly into their phone, and Sada converts that whisper into their real Egyptian Arabic voice in near real time.

Third, Instant Speak and Quick Board. If a patient cannot whisper at all, they tap large Arabic buttons, pick an AI Smart Reply, or type any sentence and speak in their own voice.

Instead of just talking about it, let us show you Sada live right now."
[Click to Slide 5.]""",
    )

    # =========================================================================
    # SLIDE 5: LIVE DEMO SLIDE (2:30 to 4:30)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_bg(s5, C_DARK)
    add_header(s5, "LIVE DEMO: Switch to Sada App", "On-Stage Software Demo", 5, dark=True)

    add_rect(s5, 1.4, 1.95, 10.53, 4.35, C_NAVY, border_color=C_CYAN, border_pt=2.5, rounded=True)
    if logo_path.exists():
        s5.shapes.add_picture(str(logo_path), Inches(5.95), Inches(2.25), width=Inches(1.4))

    add_text(
        s5,
        1.8,
        3.82,
        9.73,
        0.75,
        "LIVE STAGE DEMO  (Sada Web App)",
        size=34,
        color=C_WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        s5,
        1.8,
        4.65,
        9.73,
        1.3,
        "1. Voice Vault  (WhatsApp Rescue + Consent Gate)\n"
        "2. Live Whisper Rescue  (Hamza Whispers  ->  Real Voice Restored)\n"
        "3. Instant Speak & Smart Reply  (Live Sentence from a Shark!)",
        size=18,
        color=C_CYAN,
        align=PP_ALIGN.CENTER,
    )

    set_notes(
        s5,
        """[SLIDE 5 | 2:30 to 4:30 | LIVE DEMO - DO NOT SWAP ROLES]
STAGE ROLES:
- HAMZA acts as the patient (whispers gently into the laptop mic, then stays COMPLETELY SILENT while his real voice plays).
- LOTFE operates the laptop, switches tabs, clicks Before/After/Speak, and invites a Shark to give any live Arabic or English sentence.

STEP-BY-STEP DEMO FLOW:
1. Lotfe hits Alt+Tab to switch to http://localhost:5173 (Sada App).
2. [Tab 1 - Voice Vault, ~20 sec]: Lotfe briefly shows "Load 3 Sample Notes", points to the Consent Verified checkbox, and shows the active "Hamza - Demo Profile".
3. [Tab 2 - Live Voice Rescue, ~45 sec]:
   - Lotfe clicks "Play Sample Robotic Voice" (or key 1) for quick contrast.
   - Lotfe clicks "Record Whisper (Mic)".
   - HAMZA leans in and whispers gently: "يا ابني أنا بحبك وما تخافش عليا".
   - Lotfe clicks "Stop Recording", then "Restore My Real Voice".
   - HAMZA stands back and stays COMPLETELY SILENT with hands visible while his own warm restored voice plays out loud.
4. [Tab 3 - Instant Speak & Quick Board, ~45 sec]:
   - Lotfe taps one quick Arabic button ("أنا كويس، ما تخافوش") to show instant one-tap speech.
   - Lotfe shows AI Smart Reply ("تحب تشرب شاي ولا قهوة؟" -> clicks "شاي خفيف من فضلك").
   - Lotfe looks at the Sharks: "Would one of you like to give Hamza any sentence in Arabic or English right now?"
   - Lotfe types the Shark's sentence and clicks "Speak" while Hamza stays silent.

WIFI FALLBACK RULE:
- If Wi-Fi drops or API lags, Lotfe discreetly presses Ctrl+Shift+D to switch to DEMO MODE (Offline Backup) and says smoothly:
  "Let me switch to our offline stage vault for a clean room playback."
- Keys 1 (Before), 2 (After), and 3 (Judge Greeting) always work offline.

After applause, Alt+Tab back to PowerPoint and click to Slide 6.""",
    )

    # =========================================================================
    # SLIDE 6: MARKET GAP & COMPETITORS (4:30 to 5:15)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_bg(s6, C_LIGHT_BG)
    add_header(s6, "Why Current Options Fail Egyptian Families", "Market Gap & Competitors", 6)

    rows, cols = 5, 5
    table_shape = s6.shapes.add_table(rows, cols, Inches(0.65), Inches(1.55), Inches(12.03), Inches(4.55))
    table = table_shape.table

    col_widths = [2.63, 2.25, 2.35, 2.35, 2.45]
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)

    headers = ["Feature", "Electrolarynx\n(Neck Device)", "Apple Personal\nVoice", "Generic Arabic\nTTS Apps", "Sada (صدى)"]
    data = [
        ["Egyptian Arabic Dialect", "No (robotic buzz)", "No Arabic support", "Formal MSA only", "Yes (Native Egyptian)"],
        ["Works After Sudden Loss", "Yes (hardware)", "No (needs 15 min live)", "Yes (generic voice)", "Yes (3-5 WhatsApp notes)"],
        ["Hardware Needed", "Bulky neck device", "Expensive iPhone only", "Phone only", "Any regular phone"],
        ["Price & Local Access", "High upfront cost", "High device cost", "Low / free", "EGP 350/mo or Hospital"],
    ]

    for c, htext in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_TEAL if c == 4 else C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = htext
        r.font.name = FONT_MAIN
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for r_idx, row_vals in enumerate(data, start=1):
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            if c_idx == 4:
                cell.fill.fore_color.rgb = C_SOFT_TEAL
            else:
                cell.fill.fore_color.rgb = C_WHITE if r_idx % 2 == 1 else RGBColor(241, 245, 249)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MAIN
            r.font.size = Pt(14)
            r.font.bold = c_idx in (0, 4)
            r.font.color.rgb = C_NAVY if c_idx in (0, 4) else C_SLATE

    add_rect(s6, 0.65, 6.26, 12.03, 0.58, C_NAVY, rounded=True)
    add_text(
        s6,
        0.90,
        6.36,
        11.5,
        0.4,
        "Sada's Edge: The only voice rescue workflow built for Egyptian Arabic from everyday WhatsApp notes.",
        size=15,
        color=C_CYAN,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    set_notes(
        s6,
        """[SLIDE 6 | 4:30 to 5:15 | SPEAKER: LOTFE]
LOTFE:
"Now you might ask, does Apple already have Personal Voice? Yes, and we looked closely at it.

First, Apple Personal Voice does not support Arabic, and it requires the user to read 150 English sentences out loud for 15 minutes before they lose their voice. That does not help a stroke survivor in Cairo who already lost their voice yesterday, and most Egyptian families use affordable Android phones, not newer iPhones.

Electrolarynx devices require holding a buzzing cylinder against your neck, and generic Arabic apps sound like stiff formal newsreaders.

Sada fills the real gap: native Egyptian Arabic, works after sudden loss using old WhatsApp voice notes, runs on any normal smartphone, and fits local hospital and family budgets."
[Click to Slide 7.]""",
    )

    # =========================================================================
    # SLIDE 7: BRAND IDENTITY & TRUST (5:15 to 5:55)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_bg(s7, C_LIGHT_BG)
    add_header(s7, "Built for Emotional Warmth and Clinical Safety", "Brand Identity & Trust", 7)

    # Left Card: Brand System
    add_rect(s7, 0.65, 1.55, 6.0, 5.15, C_NAVY, rounded=True)
    if logo_path.exists():
        s7.shapes.add_picture(str(logo_path), Inches(1.0), Inches(1.88), width=Inches(1.35))
    add_text(s7, 2.55, 1.92, 3.8, 0.6, "Sada  |  صدى", size=30, color=C_WHITE, bold=True)
    add_text(s7, 2.55, 2.52, 3.8, 0.5, "Your Voice, Never Lost  |  صوتك راجعلك", size=14, color=C_CYAN, bold=True)

    add_text(
        s7,
        1.0,
        3.48,
        5.3,
        1.15,
        "Why 'Sada'? It means 'echo' in Arabic. It is short, warm, easy to say in Arabic and English, and carries the idea of your own voice returning to you.",
        size=15,
        color=C_SOFT_TEAL,
    )

    # Color swatches
    swatches = [
        ("#0F2A44", "Deep Navy\nClinical Trust", C_DARK_CARD, C_WHITE),
        ("#0EA5A4", "Teal\nWarmth & Renewal", C_TEAL, C_WHITE),
        ("#22D3EE", "Soft Cyan\nLive Voice Wave", C_CYAN, C_NAVY),
    ]
    for idx, (hex_code, label, fill_c, txt_c) in enumerate(swatches):
        sx = 1.0 + idx * 1.82
        add_rect(s7, sx, 4.90, 1.65, 1.45, fill_c, border_color=C_WHITE, border_pt=0.8, rounded=True)
        add_text(s7, sx + 0.08, 5.08, 1.49, 0.35, hex_code, size=12, color=txt_c, bold=True, align=PP_ALIGN.CENTER)
        add_text(s7, sx + 0.08, 5.45, 1.49, 0.75, label, size=12, color=txt_c, align=PP_ALIGN.CENTER)

    # Right Card: Safety & Trust Shield
    add_rect(s7, 6.95, 1.55, 5.73, 5.15, C_WHITE, border_color=C_TEAL, border_pt=2.0, rounded=True)
    add_text(s7, 7.30, 1.85, 5.0, 0.45, "SAFETY & ANTI-MISUSE SHIELD", size=14, color=C_TEAL, bold=True)
    add_text(s7, 7.30, 2.30, 5.0, 0.55, "How We Stop Voice Deepfake Abuse", size=22, color=C_NAVY, bold=True)

    trust_items = [
        "Live Speaker Consent: Before planned surgery, the patient records a short live consent phrase on video or audio.",
        "Hospital & Family Gate: For sudden stroke loss, a clinic account or verified family ID approval is required before unlocking a profile.",
        "Invisible Digital Watermark: Every generated audio clip embeds an inaudible watermark so Sada audio can always be traced.",
        "Private Encrypted Vault: Voiceprints are encrypted and never shared or used to train public models.",
    ]
    add_bullets(s7, 7.30, 3.05, 5.05, 3.4, trust_items, size=14, color=C_SLATE, space_after=12, bold_prefix=True)

    set_notes(
        s7,
        """[SLIDE 7 | 5:15 to 5:55 | SPEAKER: HAMZA]
HAMZA:
"We designed the Sada brand around two feelings: clinical trust and human warmth.

Our name, Sada, means echo. It works naturally in both Arabic and English, and our slogan 'Your Voice, Never Lost' or 'صوتك راجعلك' tells a family what we do in two words. Deep Navy gives doctors confidence, while Teal brings warmth so the app feels human, not scary.

And because voice cloning brings a very real ethical question, safety is built into day one:
Before surgery, the speaker gives live consent. After sudden voice loss, we require verified hospital or family approval. Every single clip Sada speaks carries an invisible digital watermark, and every voiceprint stays locked in an encrypted vault. Nobody can clone a stranger on Sada."
[Click to Slide 8.]""",
    )

    # =========================================================================
    # SLIDE 8: BUSINESS MODEL (5:55 to 6:40)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_bg(s8, C_LIGHT_BG)
    add_header(s8, "Three Simple Ways Hospitals and Families Pay", "Business Model & Social Impact", 8)

    plans = [
        (
            "B2B Hospital & Center License",
            "EGP 12,000 / mo",
            "Primary Growth Engine",
            [
                "Up to 20 active patients included",
                "+EGP 350 per extra active seat",
                "Clinic admin dashboard & consent verification",
                "Estimated ~81% gross margin",
            ],
            True,
        ),
        (
            "B2C Active Recovery",
            "EGP 350 / mo",
            "Home Patients & Families",
            [
                "Full Live Whisper Rescue + Instant Speak",
                "AI Smart Replies & Quick Arabic Board",
                "Works on any existing phone at home",
                "Estimated ~69% gross margin",
            ],
            False,
        ),
        (
            "B2C Voice Vault",
            "EGP 250 / year",
            "Preventive Family Backup",
            [
                "60-second recording before surgery",
                "Safe encrypted voice backup for loved ones",
                "One-time setup cost ~EGP 35",
                "Estimated ~86% gross margin",
            ],
            False,
        ),
    ]

    for idx, (title, price, tag, bullets, highlight) in enumerate(plans):
        x = 0.65 + idx * 4.10
        bg = C_NAVY if highlight else C_WHITE
        border = C_TEAL if highlight else C_BORDER
        add_rect(s8, x, 1.55, 3.83, 4.35, bg, border_color=border, border_pt=2.0 if highlight else 1.2, rounded=True)
        add_text(s8, x + 0.22, 1.75, 3.4, 0.35, tag.upper(), size=11, color=C_CYAN if highlight else C_TEAL, bold=True)
        add_text(s8, x + 0.22, 2.08, 3.4, 0.50, title, size=18, color=C_WHITE if highlight else C_NAVY, bold=True)
        add_text(s8, x + 0.22, 2.68, 3.4, 0.60, price, size=28, color=C_CYAN if highlight else C_NAVY, bold=True)
        add_rect(s8, x + 0.22, 3.35, 3.4, 0.02, C_TEAL if highlight else C_BORDER)
        add_bullets(
            s8,
            x + 0.22,
            3.52,
            3.4,
            2.25,
            bullets,
            size=13,
            color=C_SOFT_TEAL if highlight else C_SLATE,
            space_after=8,
        )

    # Buy 5, Give 1 Strip
    add_rect(s8, 0.65, 6.10, 12.03, 0.78, C_SOFT_TEAL, border_color=C_TEAL, border_pt=1.8, rounded=True)
    add_text(
        s8,
        0.95,
        6.22,
        2.7,
        0.52,
        "BUY 5, GIVE 1",
        size=20,
        color=C_NAVY,
        bold=True,
    )
    add_text(
        s8,
        3.65,
        6.20,
        8.8,
        0.58,
        "For every 5 paid accounts, Sada donates 1 free license to a public-hospital patient through NGO and corporate social responsibility partners.",
        size=14,
        color=C_SLATE,
        bold=False,
    )

    set_notes(
        s8,
        """[SLIDE 8 | 5:55 to 6:40 | SPEAKER: HAMZA]
HAMZA:
"Let us talk business. Sada makes money through three clear subscription lines.

First, our main growth engine is B2B: speech therapy clinics, stroke rehab centers, and ENT hospitals pay 12,000 EGP per month for up to 20 active patients, plus 350 EGP for any extra seat. One clinic sale brings us 20 families at once.

Second, families at home pay 350 EGP per month for Active Recovery. That is less than the cost of one private therapy session in Cairo.

Third, our preventive Voice Vault is 250 EGP per year so patients before surgery, or any family, can safely store a 60-second voice backup early.

And to make sure low-income patients are never left behind, we run a 'Buy 5, Give 1' model: for every 5 paid accounts, we donate 1 free license to a public-hospital patient with NGO and CSR partners."
[Click to Slide 9.]""",
    )

    # =========================================================================
    # SLIDE 9: UNIT ECONOMICS & FINANCIAL OUTLOOK (6:40 to 7:20)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_bg(s9, C_LIGHT_BG)
    add_header(s9, "Healthy Margins and Break-Even in Month 14 to 15", "Unit Economics & Financial Outlook", 9)

    # Left: Revenue Chart
    if rev_path.exists():
        s9.shapes.add_picture(str(rev_path), Inches(0.55), Inches(1.48), width=Inches(7.35))

    # Right: Unit Economics & Key KPI Stack
    metrics = [
        ("Fixed Monthly OpEx (Post-Funding)", "~EGP 105,000 / mo", "Sales & demos 35K • Dev/cloud 25K • Clinical support 25K • Legal/ops 20K"),
        ("Variable Cost / Active Home User", "~EGP 110 AI (~125 w/ fee)", "Illustrative at ~54 EGP/USD benchmark, caching frequent Arabic phrases"),
        ("Estimated Gross Margins", "81% B2B  •  69% B2C", "86% on Voice Vault (one-time cleanup & storage cost ~EGP 35)"),
        ("Projected Break-Even", "Month 14 to 15", "~8 partner centers + 105 home users (or 11 partner centers alone)"),
    ]

    for idx, (m_label, m_val, m_sub) in enumerate(metrics):
        y = 1.50 + idx * 1.32
        is_be = idx == 3
        add_rect(
            s9,
            8.12,
            y,
            4.56,
            1.18,
            C_NAVY if is_be else C_WHITE,
            border_color=C_TEAL if is_be else C_BORDER,
            border_pt=1.8 if is_be else 1.1,
            rounded=True,
        )
        add_text(s9, 8.32, y + 0.10, 4.16, 0.28, m_label.upper(), size=10, color=C_CYAN if is_be else C_TEAL, bold=True)
        add_text(s9, 8.32, y + 0.36, 4.16, 0.40, m_val, size=20, color=C_WHITE if is_be else C_NAVY, bold=True)
        add_text(s9, 8.32, y + 0.77, 4.16, 0.36, m_sub, size=10, color=C_SOFT_TEAL if is_be else C_SLATE)

    set_notes(
        s9,
        """[SLIDE 9 | 6:40 to 7:20 | SPEAKER: LOTFE]
LOTFE:
"Here are the unit economics behind those numbers, modeled conservatively at a 54 EGP per dollar benchmark with frequent Arabic phrases cached on-device to cut API bills.

After funding, our fixed monthly operating cost stays lean at around 105,000 EGP per month. Our variable AI cost per active home user is about 110 EGP per month, or roughly 125 EGP including payment fees. That gives us estimated gross margins of about 69% on home users, 81% on B2B clinics, and 86% on Voice Vault.

Because our costs stay light, we project break-even around Month 14 to 15, which takes roughly 8 partner centers plus 105 home subscribers, or just 11 partner centers on their own.

On the left is our illustrative revenue path: about 1.2 million EGP in Year 1 starting in Greater Cairo, growing to 4.5 million in Year 2 across Egypt, 12 million in Year 3 with a Gulf pilot, and 37.1 million by Year 5 across MENA."
[Click to Slide 10.]""",
    )

    # =========================================================================
    # SLIDE 10: USE OF FUNDS & ROADMAP (7:20 to 7:50)
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_bg(s10, C_LIGHT_BG)
    add_header(s10, "How We Deploy EGP 1.5M Over the Next 18 Months", "Use of Funds & Roadmap", 10)

    # Left: Donut chart
    if uof_path.exists():
        s10.shapes.add_picture(str(uof_path), Inches(0.55), Inches(1.55), width=Inches(6.95))

    # Right: Roadmap Timeline
    add_rect(s10, 7.75, 1.55, 4.93, 3.85, C_WHITE, border_color=C_BORDER, border_pt=1.2, rounded=True)
    add_text(s10, 8.0, 1.75, 4.4, 0.4, "GROWTH ROADMAP", size=14, color=C_TEAL, bold=True)

    milestones = [
        ("Year 1 (Greater Cairo)", "Ramp to 10 partner centers (avg 5 paying), 400 Voice Vaults, ~90 active home users (~EGP 1.2M)."),
        ("Year 2 (Egypt Expansion)", "18 partner centers, 1,800 Vaults, 350 home users; begin open-source Arabic model migration (~EGP 4.5M)."),
        ("Year 3 (Egypt + Gulf Pilot)", "45 partner centers, 6,000 Vaults, 950 home users; add Gulf Arabic dialects (~EGP 12.0M)."),
        ("Year 5 (MENA Scale)", "120 partner centers across Egypt and neighboring Arab markets (~EGP 37.1M)."),
    ]
    for idx, (m_yr, m_txt) in enumerate(milestones):
        my = 2.22 + idx * 0.78
        add_rect(s10, 8.0, my + 0.08, 0.14, 0.14, C_TEAL, rounded=True)
        add_text(s10, 8.25, my, 4.25, 0.28, m_yr, size=13, color=C_NAVY, bold=True)
        add_text(s10, 8.25, my + 0.26, 4.25, 0.46, m_txt, size=11, color=C_SLATE)

    # Phase 2 Vision callout (clearly marked future only)
    add_rect(s10, 7.75, 5.55, 4.93, 1.25, C_NAVY, border_color=C_CYAN, border_pt=1.2, rounded=True)
    add_text(s10, 8.0, 5.68, 4.45, 0.30, "PHASE 2 FUTURE VISION (NOT BUILT NOW)", size=11, color=C_CYAN, bold=True)
    add_text(
        s10,
        8.0,
        6.00,
        4.45,
        0.72,
        "Once software adoption scales, explore phone camera eye-tracking and smart throat-patch sensors for immobile ICU patients.",
        size=12,
        color=C_SOFT_TEAL,
    )

    set_notes(
        s10,
        """[SLIDE 10 | 7:20 to 7:50 | SPEAKER: LOTFE]
LOTFE:
"Every pound of our 1.5 million EGP ask has a clear job:
40%, or 600,000 EGP, goes to Product, Mobile App, and Egyptian Arabic Voice R&D, including moving toward lower-cost open-source Arabic models over time.
25%, or 375,000 EGP, funds Marketing and live Hospital Demos in Greater Cairo.
20%, or 300,000 EGP, covers Legal Setup, consent compliance, and Clinical Pilots.
And 15%, or 225,000 EGP, covers Cloud Hosting and an operating reserve.

In Year 1 we focus strictly on software in Greater Cairo, ramping toward 10 partner centers. In Phase 2, once our software base is strong, we plan to explore phone-camera eye tracking and smart throat-patch sensors for ICU patients who cannot move their hands."
[Click to Slide 11.]""",
    )

    # =========================================================================
    # SLIDE 11: THE TEAM (7:50 to 8:10)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_bg(s11, C_LIGHT_BG)
    add_header(s11, "Two Nile University Builders + Clinical Advisors", "The Team", 11)

    # Hamza Card
    add_rect(s11, 0.65, 1.60, 5.85, 3.85, C_WHITE, border_color=C_NAVY, border_pt=2.0, rounded=True)
    add_rect(s11, 0.65, 1.60, 5.85, 0.16, C_NAVY)
    add_text(s11, 0.95, 1.92, 5.25, 0.45, "Hamza Ahmed Ismael", size=24, color=C_NAVY, bold=True)
    add_text(s11, 0.95, 2.38, 5.25, 0.35, "Co-Founder & CEO  |  ID: 231002474", size=14, color=C_TEAL, bold=True)
    add_bullets(
        s11,
        0.95,
        2.90,
        5.25,
        2.3,
        [
            "Final-year Computer Science student at Nile University focused on full-stack web engineering.",
            "Ran a printing and school supplies shop in 6th of October City for 3 years (sales, pricing, and customer service).",
            "Leads hospital partnerships, product UX, and commercial growth.",
        ],
        size=14,
        color=C_SLATE,
        space_after=10,
    )

    # Lotfe Card
    add_rect(s11, 6.83, 1.60, 5.85, 3.85, C_WHITE, border_color=C_TEAL, border_pt=2.0, rounded=True)
    add_rect(s11, 6.83, 1.60, 5.85, 0.16, C_TEAL)
    add_text(s11, 7.13, 1.92, 5.25, 0.45, "Lotfe Eissah", size=24, color=C_NAVY, bold=True)
    add_text(s11, 7.13, 2.38, 5.25, 0.35, "Co-Founder & CTO  |  ID: 231001631", size=14, color=C_TEAL, bold=True)
    add_bullets(
        s11,
        7.13,
        2.90,
        5.25,
        2.3,
        [
            "Final-year Computer Science student at Nile University experienced in team web and software projects.",
            "Leads audio processing pipeline, FastAPI backend, consent checks, and cloud hosting.",
            "Drives latency optimization, caching, and Arabic model R&D.",
        ],
        size=14,
        color=C_SLATE,
        space_after=10,
    )

    # Advisors Strip
    add_rect(s11, 0.65, 5.72, 12.03, 1.08, C_NAVY, rounded=True)
    add_text(s11, 0.95, 5.86, 3.1, 0.38, "PLANNED CLINICAL ADVISORS", size=13, color=C_CYAN, bold=True)
    add_text(
        s11,
        0.95,
        6.22,
        11.4,
        0.48,
        "Part-time ENT Doctor & Speech Therapist joining during Greater Cairo hospital pilots to guide clinical safety and patient onboarding.",
        size=15,
        color=C_SOFT_TEAL,
    )

    set_notes(
        s11,
        """[SLIDE 11 | 7:50 to 8:10 | SPEAKER: HAMZA]
HAMZA:
"Why us? We combine real technical execution with street-level sales experience.

Lotfe is a final-year CS student at Nile University with strong team software experience. He leads our audio pipeline, backend, consent checks, and cloud hosting.

I am also a final-year CS student focused on full-stack web engineering, and before this I ran a printing and school supplies shop in 6th of October City for 3 years. I know how to walk into a room, price a service, close local customers, and support them.

And we are not pretending to be doctors: during our hospital pilots, we are bringing on a part-time ENT doctor and speech therapist as clinical advisors."
[Click to Slide 12.]""",
    )

    # =========================================================================
    # SLIDE 12: CLOSING & DEAL SLIDE (8:10 to 8:20)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_bg(s12, C_DARK)
    add_rect(s12, 0, 0, 13.333, 0.14, C_TEAL)
    add_rect(s12, 0, 7.36, 13.333, 0.14, C_NAVY)

    if logo_path.exists():
        s12.shapes.add_picture(str(logo_path), Inches(6.02), Inches(0.85), width=Inches(1.3))

    add_text(
        s12,
        1.0,
        2.35,
        11.33,
        0.75,
        "Sada (صدى)  |  Your Voice, Never Lost",
        size=38,
        color=C_WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        s12,
        1.0,
        3.15,
        11.33,
        0.55,
        "صوتك راجعلك  •  Human  •  Instant  •  Arabic-First",
        size=20,
        color=C_CYAN,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    # Deal Pill
    add_rect(s12, 3.0, 4.05, 7.33, 1.25, C_NAVY, border_color=C_TEAL, border_pt=2.5, rounded=True)
    add_text(
        s12,
        3.2,
        4.20,
        6.93,
        0.55,
        "EGP 1,500,000  for  15% Equity",
        size=30,
        color=C_WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        s12,
        3.2,
        4.78,
        6.93,
        0.38,
        "EGP 10M Post-Money Valuation  |  Ready for Shark Q&A",
        size=15,
        color=C_CYAN,
        align=PP_ALIGN.CENTER,
    )

    add_text(
        s12,
        1.0,
        5.85,
        11.33,
        0.95,
        "Hamza Ahmed Ismael (CEO)  &  Lotfe Eissah (CTO)  |  Nile University, Egypt\n"
        "Contact: hello@sadavoice.eg (placeholder)  |  Demo: localhost:5173",
        size=14,
        color=C_MUTED,
        align=PP_ALIGN.CENTER,
    )

    set_notes(
        s12,
        """[SLIDE 12 | 8:10 to 8:20 | SPEAKER: HAMZA & LOTFE]
HAMZA (warm, confident, looking across all Sharks):
"Sharks, losing your voice should never mean losing your identity with the people you love. With 1.5 million EGP for 15% equity, let us give thousands of Egyptian families their real voice back.

Thank you, and we are ready for your questions!"

[BOTH: Smile, stand steady, keep hands open, listen closely to the first Shark question, and use QA_SHIELD.md.]""",
    )

    prs.save(str(OUTPUT_PPTX))
    print(f"Generated 12-slide PowerPoint deck: {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_deck()
