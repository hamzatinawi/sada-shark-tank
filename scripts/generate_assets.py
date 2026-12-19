"""
Generates high-DPI visual brand assets and financial charts for Sada (صدى):
  - assets/sada_logo.png
  - assets/use_of_funds.png
  - assets/revenue_chart.png
  - assets/solution_visual.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"

NAVY = "#0F2A44"
DARK_BG = "#0B1B2B"
TEAL = "#0EA5A4"
CYAN = "#22D3EE"
SOFT_TEAL = "#EEF8F8"
SLATE = "#475569"
LIGHT_SLATE = "#94A3B8"
WHITE = "#FFFFFF"


def generate_logo(out_path: Path) -> None:
    """Create crisp anti-aliased Sada echo-wave logo PNG (1024x1024 downsampled to 512x512)."""
    scale = 2
    size = 512 * scale
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = 24 * scale
    radius = 128 * scale

    # Rounded Navy badge
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=radius,
        fill=(15, 42, 68, 255),
        outline=(14, 165, 164, 210),
        width=10 * scale,
    )

    # Warm core circle (shifted slightly left so echo waves open to the right)
    cx, cy = int(size * 0.37), int(size * 0.50)
    r_outer = int(58 * scale)
    r_inner = int(24 * scale)
    draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=(14, 165, 164, 255))
    draw.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], fill=(238, 248, 248, 255))

    # Draw smooth filled ring arcs with rounded end caps (zero Pillow line-join notches)
    def draw_arc_ring(center_x, center_y, arc_radius, start_deg, end_deg, thickness, color):
        steps = 120
        half_t = thickness / 2.0
        angles = np.linspace(np.deg2rad(start_deg), np.deg2rad(end_deg), steps)
        outer_pts = [
            (center_x + (arc_radius + half_t) * np.cos(a), center_y + (arc_radius + half_t) * np.sin(a))
            for a in angles
        ]
        inner_pts = [
            (center_x + (arc_radius - half_t) * np.cos(a), center_y + (arc_radius - half_t) * np.sin(a))
            for a in reversed(angles)
        ]
        draw.polygon(outer_pts + inner_pts, fill=color)
        for a in (angles[0], angles[-1]):
            px = center_x + arc_radius * np.cos(a)
            py = center_y + arc_radius * np.sin(a)
            draw.ellipse([px - half_t, py - half_t, px + half_t, py + half_t], fill=color)

    # Inner cyan echo arc
    draw_arc_ring(cx, cy, int(112 * scale), -46, 46, int(24 * scale), (34, 211, 238, 255))
    # Outer teal echo arc
    draw_arc_ring(cx, cy, int(176 * scale), -48, 48, int(24 * scale), (14, 165, 164, 255))
    # Left balance wave
    draw_arc_ring(cx, cy, int(102 * scale), 145, 215, int(20 * scale), (34, 211, 238, 225))

    final = img.resize((512, 512), Image.Resampling.LANCZOS)
    final.save(out_path, format="PNG")
    print(f"Generated {out_path}")


def generate_use_of_funds(out_path: Path) -> None:
    """Create clean donut chart for the EGP 1,500,000 Pre-Seed allocation."""
    labels = [
        "Product, App & Arabic Voice R&D\nEGP 600K (40%)",
        "Marketing & Hospital Demos\nEGP 375K (25%)",
        "Legal Setup & Clinical Pilots\nEGP 300K (20%)",
        "Cloud Hosting & Reserve\nEGP 225K (15%)",
    ]
    sizes = [40, 25, 20, 15]
    colors = [TEAL, CYAN, NAVY, "#64748B"]

    fig, ax = plt.subplots(figsize=(8.6, 5.2), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)

    wedges, _ = ax.pie(
        sizes,
        colors=colors,
        startangle=140,
        counterclock=False,
        wedgeprops={"width": 0.38, "edgecolor": WHITE, "linewidth": 3},
        radius=1.0,
    )

    # Center callout
    ax.text(0, 0.08, "EGP 1.5M", ha="center", va="center", fontsize=22, fontweight="bold", color=NAVY)
    ax.text(0, -0.14, "Pre-Seed Ask\n15% Equity", ha="center", va="center", fontsize=11, color=SLATE)

    # Clean right-hand legend so labels never collide
    ax.legend(
        wedges,
        labels,
        title="Allocation Breakdown",
        title_fontsize=12,
        fontsize=10.5,
        loc="center left",
        bbox_to_anchor=(0.98, 0.5),
        frameon=False,
        labelspacing=1.25,
    )
    ax.set_title("Use of Funds (EGP 1,500,000)", fontsize=15, fontweight="bold", color=NAVY, pad=12, loc="left")
    ax.set(aspect="equal")

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)
    print(f"Generated {out_path}")


def generate_revenue_chart(out_path: Path) -> None:
    """Create stacked bar chart for illustrative Y1 to Y5 revenue targets."""
    years = ["Year 1\n(Greater Cairo)", "Year 2\n(Egypt)", "Year 3\n(Egypt + Gulf Pilot)", "Year 5\n(MENA)"]
    # Exact illustrative totals matching Executive Summary & BMC: 1.2M, 4.5M, 12.0M, 37.1M
    b2b = np.array([0.72, 2.59, 6.48, 17.28])
    b2c_active = np.array([0.38, 1.47, 3.99, 14.82])
    vault = np.array([0.10, 0.44, 1.53, 5.00])
    totals = b2b + b2c_active + vault  # [1.20, 4.50, 12.00, 37.10]

    x = np.arange(len(years))
    width = 0.52

    fig, ax = plt.subplots(figsize=(8.4, 5.0), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)

    ax.bar(x, b2b, width, label="B2B Hospital & Center Licenses", color=NAVY)
    ax.bar(x, b2c_active, width, bottom=b2b, label="B2C Active Recovery", color=TEAL)
    ax.bar(x, vault, width, bottom=b2b + b2c_active, label="B2C Voice Vault", color=CYAN)

    for idx, total in enumerate(totals):
        ax.text(
            x[idx],
            total + 0.9,
            f"~EGP {total:.1f}M",
            ha="center",
            va="bottom",
            fontsize=11.5,
            fontweight="bold",
            color=NAVY,
        )

    ax.set_ylabel("Annual Revenue (EGP Millions)", fontsize=11, fontweight="bold", color=NAVY)
    ax.set_title("Illustrative Revenue Outlook (Year 1 to Year 5)", fontsize=14, fontweight="bold", color=NAVY, pad=14)
    ax.set_xticks(x)
    ax.set_xticklabels(years, fontsize=10.5, fontweight="bold", color=SLATE)
    ax.set_ylim(0, 43)
    ax.yaxis.grid(True, linestyle="--", alpha=0.35, color="#CBD5E1")
    ax.set_axisbelow(True)

    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")

    ax.legend(loc="upper left", frameon=False, fontsize=10)

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)
    print(f"Generated {out_path}")


def generate_solution_visual(out_path: Path) -> None:
    """Create crisp visual comparing legacy neck hardware vs Sada 100% software app."""
    fig, ax = plt.subplots(figsize=(10.5, 4.6), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    # Left Card: Legacy Mechanical Hardware
    left_box = patches.FancyBboxPatch(
        (0.25, 0.35),
        4.55,
        3.9,
        boxstyle="round,pad=0.12,rounding_size=0.22",
        facecolor="#F8FAFC",
        edgecolor="#CBD5E1",
        linewidth=2,
    )
    ax.add_patch(left_box)

    ax.text(2.52, 3.85, "Legacy Neck Devices", ha="center", va="center", fontsize=14.5, fontweight="bold", color=SLATE)
    ax.text(2.52, 3.45, "Electrolarynx / Robotic Apps", ha="center", va="center", fontsize=10.5, color="#64748B")

    # Flat robotic wave sketch
    wx = np.linspace(0.85, 4.2, 60)
    wy = 2.78 + 0.14 * np.sign(np.sin(wx * 12))
    ax.plot(wx, wy, color="#94A3B8", linewidth=2.2)

    legacy_points = [
        "• Pressed against the throat in public",
        "• Flat, buzzing robotic voice",
        "• High upfront cost for families",
        "• Weak or missing Egyptian Arabic",
    ]
    for i, pt in enumerate(legacy_points):
        ax.text(0.6, 2.15 - i * 0.42, pt, ha="left", va="center", fontsize=10.5, color=SLATE)

    # Center Arrow
    ax.annotate(
        "",
        xy=(5.55, 2.3),
        xytext=(4.95, 2.3),
        arrowprops={"arrowstyle": "->,head_width=0.35,head_length=0.35", "lw": 3.5, "color": TEAL},
    )

    # Right Card: Sada 100% Software App
    right_box = patches.FancyBboxPatch(
        (5.7, 0.35),
        4.55,
        3.9,
        boxstyle="round,pad=0.12,rounding_size=0.22",
        facecolor=NAVY,
        edgecolor=TEAL,
        linewidth=2.5,
    )
    ax.add_patch(right_box)

    ax.text(7.97, 3.85, "Sada (100% Software)", ha="center", va="center", fontsize=15, fontweight="bold", color=WHITE)
    ax.text(7.97, 3.45, "Regular Phone + Old WhatsApp Notes", ha="center", va="center", fontsize=10.5, color=CYAN)

    # Smooth warm human wave sketch
    hx = np.linspace(6.3, 9.65, 160)
    hy = 2.78 + 0.24 * np.sin((hx - 6.3) * 5.2) * np.sin((hx - 6.3) * 0.95)
    ax.plot(hx, hy, color=CYAN, linewidth=2.8)

    sada_points = [
        "• Zero extra hardware needed",
        "• Built from 3 to 5 old WhatsApp notes",
        "• Natural Egyptian Arabic emotion",
        "• Verified consent + invisible watermark",
    ]
    for i, pt in enumerate(sada_points):
        ax.text(6.05, 2.15 - i * 0.42, pt, ha="left", va="center", fontsize=10.5, color=SOFT_TEAL)

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)
    print(f"Generated {out_path}")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    generate_logo(ASSETS_DIR / "sada_logo.png")
    generate_use_of_funds(ASSETS_DIR / "use_of_funds.png")
    generate_revenue_chart(ASSETS_DIR / "revenue_chart.png")
    generate_solution_visual(ASSETS_DIR / "solution_visual.png")
    print("All Sada brand assets generated cleanly.")


if __name__ == "__main__":
    main()
