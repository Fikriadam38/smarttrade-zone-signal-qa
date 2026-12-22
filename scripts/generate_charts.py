import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'reports' / 'charts'
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']
plt.rcParams['axes.edgecolor'] = '#CBD5E1'
plt.rcParams['axes.linewidth'] = 0.8


def draw_node(ax, x, y, w, h, label, kind='process', highlight=False):
    if kind == 'start':
        fc = '#0F766E'
        ec = '#115E59'
        tc = 'white'
        boxstyle = 'round,pad=0.02,rounding_size=0.22'
    elif kind == 'end':
        fc = '#1E293B'
        ec = '#0F172A'
        tc = 'white'
        boxstyle = 'round,pad=0.02,rounding_size=0.22'
    elif kind == 'decision':
        fc = '#FEF3C7' if not highlight else '#FEE2E2'
        ec = '#D97706' if not highlight else '#DC2626'
        tc = '#78350F' if not highlight else '#991B1B'
        boxstyle = 'round,pad=0.02,rounding_size=0.06'
    elif kind == 'error':
        fc = '#FEE2E2'
        ec = '#DC2626'
        tc = '#991B1B'
        boxstyle = 'round,pad=0.02,rounding_size=0.08'
    elif kind == 'fix':
        fc = '#DCFCE7'
        ec = '#16A34A'
        tc = '#14532D'
        boxstyle = 'round,pad=0.02,rounding_size=0.08'
    else:
        fc = '#EFF6FF'
        ec = '#2563EB'
        tc = '#1E3A8A'
        boxstyle = 'round,pad=0.02,rounding_size=0.08'

    box = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle=boxstyle, facecolor=fc, edgecolor=ec, linewidth=1.4, zorder=3
    )
    ax.add_patch(box)
    ax.text(x, y, label, ha='center', va='center', fontsize=8.2, fontweight='bold' if kind in ('start', 'end', 'decision') else 'normal', color=tc, zorder=4)


def draw_edge(ax, p1, p2, label='', label_pos=None, rad=0.0, color='#475569'):
    conn = f'arc3,rad={rad}' if rad != 0 else 'arc3,rad=0'
    ax.annotate(
        '', xy=p2, xytext=p1,
        arrowprops=dict(arrowstyle='-|>', color=color, lw=1.25, connectionstyle=conn, shrinkA=2, shrinkB=2),
        zorder=2
    )
    if label:
        if label_pos is None:
            mx = (p1[0] + p2[0]) / 2
            my = (p1[1] + p2[1]) / 2
        else:
            mx, my = label_pos
        ax.text(mx, my, label, fontsize=7.5, fontweight='bold', color='#0F172A',
                bbox=dict(boxstyle='round,pad=0.12', facecolor='white', edgecolor='none', alpha=0.85),
                ha='center', va='center', zorder=5)


def make_cfg_validate_registration():
    fig, ax = plt.subplots(figsize=(10.5, 11.5), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 13.5)
    ax.axis('off')
    ax.set_title(
        'Control Flow Graph (CFG): validateRegistrationInput() — src/core/auth.js:47-78\n'
        'Metric Verification: N = 14 Nodes, E = 18 Edges, P = 5 Predicates  |  V(G) = E - N + 2 = 6 = P + 1',
        fontsize=10.5, fontweight='bold', color='#0F172A', pad=10
    )

    draw_node(ax, 3.0, 12.6, 2.7, 0.55, 'N1: Start / Input Payload', 'start')
    draw_node(ax, 3.0, 11.4, 3.2, 0.72, 'N2 [P1]: !fullName || len < 3 || len > 80\n(Line 48)', 'decision')
    draw_node(ax, 7.6, 11.4, 2.9, 0.62, 'N3: Return 400 Invalid Name\n(Line 49)', 'error')

    draw_node(ax, 3.0, 9.9, 3.2, 0.70, 'N4 [P2]: !email || typeof != string\n(Line 52)', 'decision')
    draw_node(ax, 7.6, 9.9, 2.9, 0.62, 'N5: Return 400 Email Required\n(Line 53)', 'error')

    draw_node(ax, 3.0, 8.6, 3.2, 0.56, 'N6: Normalize email & build regex\n(Lines 56-57)', 'process')
    draw_node(ax, 3.0, 7.3, 3.2, 0.70, 'N7 [P3]: !regex.test || len > 120\n(Line 58)', 'decision')
    draw_node(ax, 7.6, 7.3, 2.9, 0.62, 'N8: Return 400 Bad Email Format\n(Line 59)', 'error')

    draw_node(ax, 3.0, 5.8, 3.2, 0.70, 'N9 [P4]: len(pass) < 8 || > 20\n(Line 62)', 'decision')
    draw_node(ax, 7.6, 5.8, 2.9, 0.62, 'N10: Return 400 Bad Pass Length\n(Line 63)', 'error')

    draw_node(ax, 3.0, 4.3, 3.2, 0.70, 'N11 [P5]: !Alpha || !Numeric\n(Line 66)', 'decision')
    draw_node(ax, 7.6, 4.3, 2.9, 0.62, 'N12: Return 400 Need Alpha+Num\n(Line 67)', 'error')

    draw_node(ax, 3.0, 2.7, 3.2, 0.65, 'N14: Return valid=true & normalized\n(Lines 70-77)', 'fix')
    draw_node(ax, 5.3, 1.2, 2.6, 0.55, 'N13: Exit Function', 'end')

    draw_edge(ax, (3.0, 12.32), (3.0, 11.77))
    draw_edge(ax, (4.6, 11.4), (6.15, 11.4), 'T', (5.35, 11.58), color='#DC2626')
    draw_edge(ax, (3.0, 11.03), (3.0, 10.26), 'F', (2.78, 10.65), color='#16A34A')
    draw_edge(ax, (4.6, 9.9), (6.15, 9.9), 'T', (5.35, 10.08), color='#DC2626')
    draw_edge(ax, (3.0, 9.54), (3.0, 8.89), 'F', (2.78, 9.22), color='#16A34A')
    draw_edge(ax, (3.0, 8.31), (3.0, 7.66))
    draw_edge(ax, (4.6, 7.3), (6.15, 7.3), 'T', (5.35, 7.48), color='#DC2626')
    draw_edge(ax, (3.0, 6.94), (3.0, 6.16), 'F', (2.78, 6.55), color='#16A34A')
    draw_edge(ax, (4.6, 5.8), (6.15, 5.8), 'T', (5.35, 5.98), color='#DC2626')
    draw_edge(ax, (3.0, 5.44), (3.0, 4.66), 'F', (2.78, 5.05), color='#16A34A')
    draw_edge(ax, (4.6, 4.3), (6.15, 4.3), 'T', (5.35, 4.48), color='#DC2626')
    draw_edge(ax, (3.0, 3.94), (3.0, 3.04), 'F', (2.78, 3.5), color='#16A34A')

    draw_edge(ax, (3.0, 2.36), (4.6, 1.48))
    for y_err in [11.4, 9.9, 7.3, 5.8, 4.3]:
        ax.plot([9.05, 9.45], [y_err, y_err], color='#DC2626', lw=1.1)
    ax.plot([9.45, 9.45], [11.4, 1.2], color='#DC2626', lw=1.1)
    draw_edge(ax, (9.45, 1.2), (6.61, 1.2), color='#DC2626')

    ax.text(
        0.4, 0.35,
        'Basis Paths (6): P1: N1-N2-N3-N13 | P2: N1-N2-N4-N5-N13 | P3: ...-N7-N8-N13 | P4: ...-N9-N10-N13 | P5: ...-N11-N12-N13 | P6: ...-N14-N13',
        fontsize=7.8, color='#334155', bbox=dict(boxstyle='round,pad=0.3', facecolor='#F8FAFC', edgecolor='#CBD5E1')
    )
    plt.tight_layout()
    fig.savefig(OUT / 'cfg_validate_registration.png', bbox_inches='tight')
    plt.close(fig)


def make_cfg_calculate_risk():
    fig, ax = plt.subplots(figsize=(10.5, 11.2), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 13.0)
    ax.axis('off')
    ax.set_title(
        'Control Flow Graph (CFG): calculateRiskParams() — src/core/risk.js:6-49\n'
        'Metric Verification: N = 14 Nodes, E = 18 Edges, P = 5 Predicates  |  V(G) = E - N + 2 = 6 = P + 1',
        fontsize=10.5, fontweight='bold', color='#0F172A', pad=10
    )

    draw_node(ax, 3.2, 12.1, 2.9, 0.55, 'N1: Start / Parse bal, risk, sl (L6-9)', 'start')
    draw_node(ax, 3.2, 10.9, 3.3, 0.68, 'N2 [P1]: !Finite || <= 0\n(Line 11)', 'decision')
    draw_node(ax, 7.8, 10.9, 2.8, 0.62, 'N3: Return valid=false (<= 0)\n(Lines 12-15)', 'error')

    draw_node(ax, 3.2, 9.4, 3.3, 0.68, 'N4 [P2]: risk > 100 [BUG-04a]\n(Line 18)', 'decision', highlight=True)
    draw_node(ax, 7.8, 9.4, 2.8, 0.62, 'N5: Return valid=false (>100%)\n(Lines 19-22)', 'error')

    draw_node(ax, 3.2, 7.9, 3.3, 0.65, 'N6 [P3]: instrument === "btc"\n(Line 27)', 'decision')
    draw_node(ax, 7.2, 7.9, 2.3, 0.56, 'N7: pipValue = 0.01\n(Line 28)', 'process')

    draw_node(ax, 3.2, 6.4, 3.3, 0.65, 'N8 [P4]: instrument === "forex"\n(Line 29)', 'decision')
    draw_node(ax, 7.2, 6.4, 2.3, 0.56, 'N9: pipValue = 0.10\n(Line 30)', 'process')

    draw_node(ax, 3.2, 5.0, 3.5, 0.60, 'N10: Calc riskAmount & rawLot\n(Lines 25, 33-34)', 'process')
    draw_node(ax, 3.2, 3.6, 3.3, 0.68, 'N11 [P5]: rawLot < 0.01 [BUG-04b]\n(Lines 35, 45)', 'decision', highlight=True)
    draw_node(ax, 1.8, 2.2, 2.8, 0.64, 'N12: Clamp lot="0.01"\n+ Warning Min Broker', 'fix')
    draw_node(ax, 5.4, 2.2, 2.8, 0.64, 'N13: lot=rawLot.toFixed(2)\nwarning=null', 'process')
    draw_node(ax, 5.0, 0.9, 2.6, 0.54, 'N14: Return / Exit', 'end')

    draw_edge(ax, (3.2, 11.82), (3.2, 11.25))
    draw_edge(ax, (4.86, 10.9), (6.39, 10.9), 'T', (5.6, 11.08), color='#DC2626')
    draw_edge(ax, (3.2, 10.55), (3.2, 9.75), 'F', (2.98, 10.15), color='#16A34A')
    draw_edge(ax, (4.86, 9.4), (6.39, 9.4), 'T', (5.6, 9.58), color='#DC2626')
    draw_edge(ax, (3.2, 9.05), (3.2, 8.23), 'F', (2.98, 8.65), color='#16A34A')
    draw_edge(ax, (4.86, 7.9), (6.04, 7.9), 'T', (5.45, 8.08), color='#2563EB')
    draw_edge(ax, (3.2, 7.56), (3.2, 6.73), 'F', (2.98, 7.15))
    draw_edge(ax, (4.86, 6.4), (6.04, 6.4), 'T', (5.45, 6.58), color='#2563EB')
    draw_edge(ax, (3.2, 6.06), (3.2, 5.31), 'F (xau)', (2.8, 5.7))
    draw_edge(ax, (7.2, 7.61), (4.96, 5.15), rad=-0.22)
    draw_edge(ax, (7.2, 6.11), (4.96, 5.0), rad=-0.12)
    draw_edge(ax, (3.2, 4.69), (3.2, 3.95))
    draw_edge(ax, (2.4, 3.25), (1.8, 2.53), 'T', (1.9, 2.95), color='#16A34A')
    draw_edge(ax, (4.2, 3.25), (5.4, 2.53), 'F', (4.95, 2.95), color='#2563EB')
    draw_edge(ax, (1.8, 1.87), (3.7, 1.05))
    draw_edge(ax, (5.4, 1.87), (5.0, 1.18))
    ax.plot([9.21, 9.55], [10.9, 10.9], color='#DC2626', lw=1.1)
    ax.plot([9.21, 9.55], [9.4, 9.4], color='#DC2626', lw=1.1)
    ax.plot([9.55, 9.55], [10.9, 0.9], color='#DC2626', lw=1.1)
    draw_edge(ax, (9.55, 0.9), (6.31, 0.9), color='#DC2626')

    ax.text(
        0.35, 0.22,
        'Highlight Merah/Hijau: Jalur BUG-04a (risk > 100%) & BUG-04b (micro lot clamping >= 0.01) yg tervalidasi UT-RISK-03 & UT-RISK-04.',
        fontsize=7.8, color='#334155', bbox=dict(boxstyle='round,pad=0.3', facecolor='#F8FAFC', edgecolor='#CBD5E1')
    )
    plt.tight_layout()
    fig.savefig(OUT / 'cfg_calculate_risk.png', bbox_inches='tight')
    plt.close(fig)


def make_cfg_calculate_pivot():
    fig, ax = plt.subplots(figsize=(10.8, 12.2), dpi=220)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 14.2)
    ax.axis('off')
    ax.set_title(
        'Control Flow Graph (CFG): calculatePivotPoints() — src/core/smc.js:139-173\n'
        'Metric Verification: N = 16 Nodes, E = 21 Edges, P = 6 Predicates  |  V(G) = E - N + 2 = 7 = P + 1',
        fontsize=10.5, fontweight='bold', color='#0F172A', pad=10
    )

    draw_node(ax, 3.0, 13.4, 2.8, 0.52, 'N1: Start / Parse h, l, c (L140-142)', 'start')
    draw_node(ax, 3.0, 12.2, 3.3, 0.68, 'N2 [P1]: !Finite || h/l/c <= 0\n(Line 144)', 'decision')
    draw_node(ax, 7.9, 12.2, 2.8, 0.58, 'N3: Return valid=false (<=0)\n(Line 145)', 'error')
    draw_node(ax, 3.0, 10.7, 3.3, 0.68, 'N4 [P2]: l > h [BUG-11]\n(Line 148)', 'decision', highlight=True)
    draw_node(ax, 7.9, 10.7, 2.8, 0.58, 'N5: Return valid=false (Low>High)\n(Line 149)', 'error')
    draw_node(ax, 3.0, 9.3, 3.4, 0.58, 'N6: Hitung Pivot, R1/R2, S1/S2\nDefault bias="NETRAL" (L152-158)', 'process')

    draw_node(ax, 3.0, 7.9, 2.8, 0.62, 'N7 [P3]: c > r1\n(Line 159)', 'decision')
    draw_node(ax, 7.4, 7.9, 2.5, 0.54, 'N8: bias="BULLISH_KUAT"', 'fix')

    draw_node(ax, 3.0, 6.5, 2.8, 0.62, 'N9 [P4]: c > pivot\n(Line 160)', 'decision')
    draw_node(ax, 7.4, 6.5, 2.5, 0.54, 'N10: bias="BULLISH"', 'process')

    draw_node(ax, 3.0, 5.1, 2.8, 0.62, 'N11 [P5]: c < s1\n(Line 161)', 'decision')
    draw_node(ax, 7.4, 5.1, 2.5, 0.54, 'N12: bias="BEARISH_KUAT"', 'process')

    draw_node(ax, 3.0, 3.7, 2.8, 0.62, 'N13 [P6]: c < pivot\n(Line 162)', 'decision')
    draw_node(ax, 7.4, 3.7, 2.5, 0.54, 'N14: bias="BEARISH"', 'process')

    draw_node(ax, 4.5, 2.1, 3.4, 0.58, 'N15: Return { valid: true, pivot..bias }\n(Lines 164-172)', 'fix')
    draw_node(ax, 6.2, 0.8, 2.6, 0.52, 'N16: Exit Function', 'end')

    draw_edge(ax, (3.0, 13.13), (3.0, 12.55))
    draw_edge(ax, (4.66, 12.2), (6.49, 12.2), 'T', (5.55, 12.38), color='#DC2626')
    draw_edge(ax, (3.0, 11.85), (3.0, 11.05), 'F', (2.78, 11.45), color='#16A34A')
    draw_edge(ax, (4.66, 10.7), (6.49, 10.7), 'T', (5.55, 10.88), color='#DC2626')
    draw_edge(ax, (3.0, 10.35), (3.0, 9.6), 'F', (2.78, 9.98), color='#16A34A')
    draw_edge(ax, (3.0, 9.0), (3.0, 8.22))

    for y_d, y_nxt in [(7.9, 6.5), (6.5, 5.1), (5.1, 3.7)]:
        draw_edge(ax, (4.41, y_d), (6.14, y_d), 'T', (5.25, y_d + 0.16), color='#2563EB')
        draw_edge(ax, (3.0, y_d - 0.32), (3.0, y_nxt + 0.32), 'F', (2.78, (y_d + y_nxt) / 2))
    draw_edge(ax, (4.41, 3.7), (6.14, 3.7), 'T', (5.25, 3.86), color='#2563EB')
    draw_edge(ax, (3.0, 3.38), (3.7, 2.4), 'F (NETRAL)', (2.7, 2.85))

    for y_b in [7.9, 6.5, 5.1, 3.7]:
        ax.plot([8.66, 9.15], [y_b, y_b], color='#2563EB', lw=1.0)
    ax.plot([9.15, 9.15], [7.9, 2.1], color='#2563EB', lw=1.0)
    draw_edge(ax, (9.15, 2.1), (6.21, 2.1), color='#2563EB')
    draw_edge(ax, (4.5, 1.8), (5.7, 1.07))

    for y_er in [12.2, 10.7]:
        ax.plot([9.31, 9.85], [y_er, y_er], color='#DC2626', lw=1.1)
    ax.plot([9.85, 9.85], [12.2, 0.8], color='#DC2626', lw=1.1)
    draw_edge(ax, (9.85, 0.8), (7.51, 0.8), color='#DC2626')

    plt.tight_layout()
    fig.savefig(OUT / 'cfg_calculate_pivot.png', bbox_inches='tight')
    plt.close(fig)


def make_cfg_analyze_smc():
    fig, ax = plt.subplots(figsize=(13.5, 13.0), dpi=220)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 14.5)
    ax.axis('off')
    ax.set_title(
        'Control Flow Graph (CFG): analyzeSMC() — src/core/smc.js:35-133\n'
        'Metric Verification: N = 30 Nodes, E = 43 Edges, P = 14 Predicates (2 Loops + 12 Branches)  |  V(G) = 43 - 30 + 2 = 15 = P + 1',
        fontsize=11, fontweight='bold', color='#0F172A', pad=10
    )

    draw_node(ax, 2.4, 13.8, 3.3, 0.50, 'N1: Start analyzeSMC() (L35)', 'start')
    draw_node(ax, 2.4, 12.8, 3.0, 0.62, 'N2 [P1]: !Array || candles.len < 5 (L36)', 'decision')
    draw_node(ax, 7.2, 12.8, 2.6, 0.55, 'N3: Return ANALYZING (L37-43)', 'error')

    draw_node(ax, 2.4, 11.7, 3.0, 0.55, 'N4: findSwingPoints & init (L46-51)', 'process')
    draw_node(ax, 2.4, 10.6, 3.1, 0.62, 'N5 [P2]: SH.len>=2 && SL.len>=2 (L53)', 'decision')
    draw_node(ax, 7.2, 10.6, 2.6, 0.55, 'N6: conf=30, Collect swing (L121)', 'process')

    draw_node(ax, 2.4, 9.5, 3.1, 0.52, 'N7: Calc isHH, isHL, isLH, isLL (L54-62)', 'process')

    # Main Structural Switch Cascade
    draw_node(ax, 2.4, 8.3, 2.7, 0.62, 'N8 [P3]: isHH && isHL (L64)', 'decision')
    draw_node(ax, 6.2, 8.3, 2.4, 0.56, 'N9 [P4]: price > lastSH?', 'decision')
    draw_node(ax, 9.6, 8.8, 2.5, 0.52, 'N10 [P5 Loop]: i=SH..0\n(BOS Bullish BUY 90%)', 'decision')
    draw_node(ax, 12.6, 8.8, 2.0, 0.54, 'N11 [P6]: close<open?\n-> N12: Set Bear OB', 'fix')
    draw_node(ax, 9.6, 7.8, 2.5, 0.50, 'N13: Wait BOS BUY 70% (L77)', 'process')

    draw_node(ax, 2.4, 6.6, 2.7, 0.62, 'N14 [P7]: isLL && isLH (L81)', 'decision')
    draw_node(ax, 6.2, 6.6, 2.4, 0.56, 'N15 [P8]: price < lastSL?', 'decision')
    draw_node(ax, 9.6, 7.1, 2.5, 0.52, 'N16 [P9 Loop]: i=SL..0\n(BOS Bearish SELL 90%)', 'decision')
    draw_node(ax, 12.6, 7.1, 2.0, 0.54, 'N17 [P10]: close>open?\n-> N18: Set Bull OB', 'fix')
    draw_node(ax, 9.6, 6.1, 2.5, 0.50, 'N19: Wait BOS SELL 70% (L94)', 'process')

    draw_node(ax, 2.4, 5.0, 2.7, 0.58, 'N20 [P11]: isHH && isLL (L98)', 'decision')
    draw_node(ax, 6.4, 5.0, 2.5, 0.50, 'N21: VOLATILE conf=50 (L99)', 'process')

    draw_node(ax, 2.4, 3.9, 2.7, 0.58, 'N22 [P12]: isHL && isLH (L102)', 'decision')
    draw_node(ax, 6.4, 3.9, 2.5, 0.50, 'N23: SIDEWAYS conf=55 (L103)', 'process')

    draw_node(ax, 2.4, 2.8, 2.9, 0.58, 'N24 [P13]: isHH && !isHL && <prevSL', 'decision')
    draw_node(ax, 6.4, 2.8, 2.6, 0.50, 'N25: CHoCH_BEAR SELL 85% (L107)', 'fix')

    draw_node(ax, 2.4, 1.7, 2.9, 0.58, 'N26 [P14]: isLL && !isLH && >prevSH', 'decision')
    draw_node(ax, 6.4, 1.7, 2.6, 0.50, 'N29: CHoCH_BULL BUY 85% (L112)', 'fix')
    draw_node(ax, 2.4, 0.7, 2.8, 0.48, 'N30: Struktur Belum Jelas conf=45', 'process')

    draw_node(ax, 10.6, 1.7, 2.6, 0.55, 'N27: Return SMC Result (L125-132)', 'fix')
    draw_node(ax, 10.6, 0.6, 2.2, 0.48, 'N28: Exit Function', 'end')

    # Edges top
    draw_edge(ax, (2.4, 13.55), (2.4, 13.12))
    draw_edge(ax, (3.91, 12.8), (5.89, 12.8), 'T', (4.85, 12.96), color='#DC2626')
    draw_edge(ax, (2.4, 12.48), (2.4, 11.98), 'F')
    draw_edge(ax, (2.4, 11.42), (2.4, 10.92))
    draw_edge(ax, (3.96, 10.6), (5.89, 10.6), 'F', (4.9, 10.76))
    draw_edge(ax, (2.4, 10.28), (2.4, 9.77), 'T')
    draw_edge(ax, (2.4, 9.23), (2.4, 8.62))

    # Cascade spine & right branches
    draw_edge(ax, (3.76, 8.3), (4.99, 8.3), 'T', (4.35, 8.46))
    draw_edge(ax, (7.41, 8.45), (8.34, 8.75), 'T')
    draw_edge(ax, (10.86, 8.85), (11.59, 8.85), 'loop')
    draw_edge(ax, (12.6, 8.52), (10.4, 8.55), 'F', rad=-0.25)
    draw_edge(ax, (7.41, 8.15), (8.34, 7.85), 'F')

    draw_edge(ax, (2.4, 7.98), (2.4, 6.92), 'F')
    draw_edge(ax, (3.76, 6.6), (4.99, 6.6), 'T', (4.35, 6.76))
    draw_edge(ax, (7.41, 6.75), (8.34, 7.05), 'T')
    draw_edge(ax, (10.86, 7.15), (11.59, 7.15), 'loop')
    draw_edge(ax, (12.6, 6.82), (10.4, 6.85), 'F', rad=-0.25)
    draw_edge(ax, (7.41, 6.45), (8.34, 6.15), 'F')

    draw_edge(ax, (2.4, 6.28), (2.4, 5.3), 'F')
    draw_edge(ax, (3.76, 5.0), (5.14, 5.0), 'T')
    draw_edge(ax, (2.4, 4.7), (2.4, 4.2), 'F')
    draw_edge(ax, (3.76, 3.9), (5.14, 3.9), 'T')
    draw_edge(ax, (2.4, 3.6), (2.4, 3.1), 'F')
    draw_edge(ax, (3.86, 2.8), (5.09, 2.8), 'T')
    draw_edge(ax, (2.4, 2.5), (2.4, 2.0), 'F')
    draw_edge(ax, (3.86, 1.7), (5.09, 1.7), 'T')
    draw_edge(ax, (2.4, 1.4), (2.4, 0.95), 'F')

    # Merge into N27 & Exit N28
    for px, py in [(8.51, 10.6), (13.61, 8.8), (10.86, 7.8), (13.61, 7.1), (10.86, 6.1), (7.66, 5.0), (7.66, 3.9), (7.71, 2.8), (7.71, 1.7)]:
        draw_edge(ax, (px, py), (10.6, 1.98), color='#64748B', rad=0.05)
    draw_edge(ax, (3.81, 0.7), (9.29, 1.65), color='#64748B')
    draw_edge(ax, (10.6, 1.42), (10.6, 0.85))
    draw_edge(ax, (8.51, 12.8), (11.71, 0.6), color='#DC2626', rad=-0.22)

    plt.tight_layout()
    fig.savefig(OUT / 'cfg_analyze_smc.png', bbox_inches='tight')
    plt.close(fig)


def make_cfg_evaluate_news():
    fig, ax = plt.subplots(figsize=(10.0, 8.8), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10.5)
    ax.axis('off')
    ax.set_title(
        'Control Flow Graph (CFG): evaluateNewsRelease() — src/core/news.js:62-94\n'
        'Metric Verification: N = 9 Nodes, E = 11 Edges, P = 3 Predicates  |  V(G) = E - N + 2 = 4 = P + 1',
        fontsize=10.5, fontweight='bold', color='#0F172A', pad=10
    )

    draw_node(ax, 3.0, 9.6, 3.4, 0.55, 'N1: Start / Parse actVal, fcVal (L62-64)', 'start')
    draw_node(ax, 3.0, 8.2, 3.4, 0.68, 'N2 [P1]: isNaN(actVal) || isNaN(fcVal)\n(Line 66)', 'decision')
    draw_node(ax, 7.6, 8.2, 3.0, 0.62, 'N3: Return valid=false (WAIT)\n(Line 67)', 'error')

    draw_node(ax, 3.0, 6.6, 3.4, 0.68, 'N4 [P2]: actVal > fcVal\n(Line 70)', 'decision')
    draw_node(ax, 7.6, 6.6, 3.0, 0.62, 'N5: Return SELL (baseSell=78)\n(Lines 71-76)', 'fix')

    draw_node(ax, 3.0, 5.0, 3.4, 0.68, 'N6 [P3]: actVal < fcVal\n(Line 79)', 'decision')
    draw_node(ax, 7.6, 5.0, 3.0, 0.62, 'N7: Return BUY (baseSell=22)\n(Lines 80-85)', 'fix')

    draw_node(ax, 3.0, 3.3, 3.4, 0.62, 'N8: Return WAIT In-Line (baseSell=50)\n(Lines 88-93)', 'process')
    draw_node(ax, 5.4, 1.5, 2.8, 0.55, 'N9: Exit Function', 'end')

    draw_edge(ax, (3.0, 9.32), (3.0, 8.55))
    draw_edge(ax, (4.71, 8.2), (6.09, 8.2), 'T', (5.4, 8.38), color='#DC2626')
    draw_edge(ax, (3.0, 7.85), (3.0, 6.95), 'F', (2.78, 7.4), color='#16A34A')
    draw_edge(ax, (4.71, 6.6), (6.09, 6.6), 'T', (5.4, 6.78), color='#2563EB')
    draw_edge(ax, (3.0, 6.25), (3.0, 5.35), 'F', (2.78, 5.8))
    draw_edge(ax, (4.71, 5.0), (6.09, 5.0), 'T', (5.4, 5.18), color='#16A34A')
    draw_edge(ax, (3.0, 4.65), (3.0, 3.62), 'F', (2.78, 4.12))

    draw_edge(ax, (3.0, 2.98), (4.5, 1.78))
    for y_out in [8.2, 6.6, 5.0]:
        ax.plot([9.11, 9.5], [y_out, y_out], color='#475569', lw=1.1)
    ax.plot([9.5, 9.5], [8.2, 1.5], color='#475569', lw=1.1)
    draw_edge(ax, (9.5, 1.5), (6.81, 1.5), color='#475569')

    ax.text(
        0.35, 0.45,
        'Basis Paths (4): P1: N1-N2-N3-N9 (UT-NEWS-04) | P2: N1-N2-N4-N5-N9 (UT-NEWS-02 GDP 4.3%) | P3: ...-N6-N7-N9 (PPI 0.3%) | P4: ...-N8-N9 (PCE 0.3%)',
        fontsize=7.6, color='#334155', bbox=dict(boxstyle='round,pad=0.3', facecolor='#F8FAFC', edgecolor='#CBD5E1')
    )
    plt.tight_layout()
    fig.savefig(OUT / 'cfg_evaluate_news.png', bbox_inches='tight')
    plt.close(fig)


def make_ci_comparison_chart():
    fig, ax = plt.subplots(figsize=(9.5, 5.0), dpi=220)
    suites = [
        'Vitest Unit Tests\n(29 Assertions)',
        'Newman API Modul 01-03\n(47 Assertions)',
        'Newman CSV Data-Driven\n(28 Assertions)'
    ]
    run1_pass = [24, 41, 26]
    run1_fail = [5, 6, 2]
    run2_pass = [29, 47, 28]
    run2_fail = [0, 0, 0]

    x = np.arange(len(suites))
    w = 0.34

    b1p = ax.bar(x - w / 2, run1_pass, w, label='Run 1 (Pre-Fix 1638ec1) PASS', color='#60A5FA')
    b1f = ax.bar(x - w / 2, run1_fail, w, bottom=run1_pass, label='Run 1 (Pre-Fix 1638ec1) FAIL (Genuine Defects)', color='#EF4444')
    b2p = ax.bar(x + w / 2, run2_pass, w, label='Run 2 (Post-Fix fa7e01c) PASS', color='#10B981')

    for i in range(len(suites)):
        ax.text(x[i] - w / 2, run1_pass[i] / 2, str(run1_pass[i]), ha='center', va='center', color='white', fontweight='bold', fontsize=9)
        ax.text(x[i] - w / 2, run1_pass[i] + run1_fail[i] + 0.8, f'FAIL: {run1_fail[i]}', ha='center', va='bottom', color='#DC2626', fontweight='bold', fontsize=9)
        ax.text(x[i] + w / 2, run2_pass[i] + 0.8, f'PASS: {run2_pass[i]}/0 Fail', ha='center', va='bottom', color='#047857', fontweight='bold', fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels(suites, fontsize=9.5, fontweight='bold')
    ax.set_ylabel('Jumlah Test Case / Assertions', fontsize=10, fontweight='bold')
    ax.set_ylim(0, 56)
    ax.set_title('CI Evidence: Run 1 Failed (Pre-Fix Baseline) vs Run 2 Passed (Post-Fix Verification)', fontsize=11.5, fontweight='bold', pad=12)
    ax.grid(axis='y', linestyle='--', alpha=0.35)
    ax.legend(loc='upper right', fontsize=8.5)
    plt.tight_layout()
    fig.savefig(OUT / 'chart_ci_comparison.png', bbox_inches='tight')
    plt.close(fig)


def make_defect_chart():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.4), dpi=220)

    sev_labels = ['Critical (P0)', 'Major (P1)', 'Minor (P2/P3)']
    sev_counts = [1, 7, 4]
    sev_colors = ['#DC2626', '#F59E0B', '#3B82F6']
    bars1 = ax1.bar(sev_labels, sev_counts, color=sev_colors, width=0.55)
    for b, c in zip(bars1, sev_counts):
        ax1.text(b.get_x() + b.get_width() / 2, c + 0.15, f'{c} ({c/12*100:.1f}%)', ha='center', va='bottom', fontweight='bold', fontsize=9.5)
    ax1.set_ylim(0, 9)
    ax1.set_title('Distribusi 12 Bug Riil per Severity', fontsize=10.5, fontweight='bold')
    ax1.set_ylabel('Jumlah Defect', fontweight='bold')
    ax1.grid(axis='y', linestyle='--', alpha=0.35)

    mod_labels = ['Modul 1\nAuth & Lifecycle', 'Modul 2\nSMC, Signal & Proxy', 'Modul 3\nRisk, Pivot & News']
    mod_counts = [3, 6, 3]
    mod_colors = ['#6366F1', '#0D9488', '#EC4899']
    bars2 = ax2.bar(mod_labels, mod_counts, color=mod_colors, width=0.55)
    for b, c in zip(bars2, mod_counts):
        ax2.text(b.get_x() + b.get_width() / 2, c + 0.15, f'{c} Bugs', ha='center', va='bottom', fontweight='bold', fontsize=9.5)
    ax2.set_ylim(0, 8)
    ax2.set_title('Distribusi 12 Bug Riil per Modul Fungsional', fontsize=10.5, fontweight='bold')
    ax2.set_ylabel('Jumlah Defect', fontweight='bold')
    ax2.grid(axis='y', linestyle='--', alpha=0.35)

    fig.suptitle('Metrik Defect SmartTrade Zone Signal (100% Fixed & Verified Post-Fix)', fontsize=12, fontweight='bold', y=1.02)
    plt.tight_layout()
    fig.savefig(OUT / 'chart_defect_severity.png', bbox_inches='tight')
    plt.close(fig)


def make_coverage_and_perf_chart():
    with open(ROOT / 'reports' / 'perf' / 'perf-security-summary.json', 'r', encoding='utf-8') as f:
        perf = json.load(f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.7), dpi=220)

    # Panel 1: Real V8 coverage from Vitest run
    files = ['auth.js', 'news.js', 'risk.js', 'smc.js', 'All Files']
    stmts = [97.64, 100.0, 100.0, 100.0, 99.19]
    branches = [95.45, 56.66, 100.0, 100.0, 90.19]
    x = np.arange(len(files))
    w = 0.36
    b1 = ax1.bar(x - w / 2 - 0.02, stmts, w, label='% Statements', color='#2563EB')
    b2 = ax1.bar(x + w / 2 + 0.02, branches, w, label='% Branches', color='#10B981')
    ax1.axhline(70, color='#DC2626', linestyle='--', linewidth=1.4, label='Target Min. UAS (70%)')
    for i in range(len(files)):
        s_txt = '100%' if stmts[i] == 100 else f'{stmts[i]:.1f}%'
        b_txt = '100%' if branches[i] == 100 else f'{branches[i]:.1f}%'
        ax1.text(x[i] - w / 2 - 0.02, stmts[i] + 1.5, s_txt, ha='center', va='bottom', fontsize=7.3, fontweight='bold')
        ax1.text(x[i] + w / 2 + 0.02, branches[i] + 1.5, b_txt, ha='center', va='bottom', fontsize=7.3, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(files, fontsize=9, fontweight='bold')
    ax1.set_ylim(0, 114)
    ax1.set_ylabel('Persentase Coverage (%)', fontweight='bold')
    ax1.set_title('White-Box Coverage (Vitest V8)', fontsize=10.5, fontweight='bold')
    ax1.legend(loc='lower right', fontsize=8)
    ax1.grid(axis='y', linestyle='--', alpha=0.35)

    # Panel 2: Real latency per endpoint
    ep_data = perf['performance']['perEndpoint']
    eps = [k.replace('GET ', '').replace('POST ', '') for k in ep_data.keys()]
    avgs = [v['avgMs'] for v in ep_data.values()]
    p95s = [v['p95Ms'] for v in ep_data.values()]
    y = np.arange(len(eps))
    h = 0.35
    ax2.barh(y - h / 2, avgs, h, label='Average (ms)', color='#0EA5E9')
    ax2.barh(y + h / 2, p95s, h, label='P95 Latency (ms)', color='#F59E0B')
    for i in range(len(eps)):
        ax2.text(avgs[i] + 0.6, y[i] - h / 2, f'{avgs[i]} ms', va='center', fontsize=8)
        ax2.text(p95s[i] + 0.6, y[i] + h / 2, f'{p95s[i]} ms', va='center', fontsize=8, fontweight='bold')
    ax2.set_yticks(y)
    ax2.set_yticklabels(eps, fontsize=8.5, fontweight='bold')
    ax2.set_xlim(0, 42)
    ax2.set_xlabel('Response Time (ms) — SLA p95 < 200 ms', fontweight='bold')
    ax2.set_title(f"Load Test 1,500 Req ({perf['performance']['throughputRps']} req/s, 0% Err)", fontsize=10.5, fontweight='bold')
    ax2.legend(loc='lower right', fontsize=8)
    ax2.grid(axis='x', linestyle='--', alpha=0.35)

    plt.tight_layout()
    fig.savefig(OUT / 'chart_coverage_and_perf.png', bbox_inches='tight')
    plt.close(fig)


def make_roi_chart():
    # Aligned with Pertemuan 5 lecture formula: ROI Automation vs Manual regression cost per sprint
    cycles = np.arange(1, 13)
    manual_per_cycle_hours = 4.5
    auto_setup_hours = 16.0
    auto_per_cycle_hours = 0.25
    manual_cum = cycles * manual_per_cycle_hours
    auto_cum = auto_setup_hours + cycles * auto_per_cycle_hours

    fig, ax = plt.subplots(figsize=(8.8, 4.4), dpi=220)
    ax.plot(cycles, manual_cum, marker='o', lw=2.2, color='#EF4444', label='Kumulatif Manual Testing (4.5 jam/siklus)')
    ax.plot(cycles, auto_cum, marker='s', lw=2.2, color='#10B981', label='Kumulatif Automated Testing (16 jam setup + 0.25 jam/siklus)')

    breakeven = auto_setup_hours / (manual_per_cycle_hours - auto_per_cycle_hours)
    ax.axvline(breakeven, color='#6366F1', linestyle='--', lw=1.4, label=f'Titik Break-Even (Siklus ke-{breakeven:.1f})')
    ax.fill_between(cycles[cycles >= breakeven], auto_cum[cycles >= breakeven], manual_cum[cycles >= breakeven],
                    color='#10B981', alpha=0.14, label='Net Savings (ROI Positif)')

    ax.set_xlabel('Siklus Eksekusi Regresi / Rilis (Push CI)', fontweight='bold')
    ax.set_ylabel('Total Upaya Kumulatif (Jam Orang)', fontweight='bold')
    ax.set_title('Analisis Break-Even & ROI Otomasi Testing (Konsep Pertemuan 5 — Strategi Testing)', fontsize=10.5, fontweight='bold')
    ax.set_xticks(cycles)
    ax.grid(True, linestyle='--', alpha=0.35)
    ax.legend(loc='upper left', fontsize=8.5)
    plt.tight_layout()
    fig.savefig(OUT / 'chart_roi_otomasi.png', bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    make_cfg_validate_registration()
    make_cfg_calculate_risk()
    make_cfg_calculate_pivot()
    make_cfg_analyze_smc()
    make_cfg_evaluate_news()
    make_ci_comparison_chart()
    make_defect_chart()
    make_coverage_and_perf_chart()
    make_roi_chart()
    print('All 8 charts/CFG PNGs generated in:', OUT)
