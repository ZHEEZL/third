"""Библиотека рисования комикса: персонажи, узлы, стрелки, облачка, страницы."""
import html, re, base64, os

INK = "#1f2937"
H1 = 364          # высота обычного кадра (в единицах viewBox)
W1 = 400          # ширина обычного кадра
W2 = 817          # ширина двойного кадра
H2 = 745          # высота двойного по вертикали кадра
HERE = os.path.dirname(os.path.abspath(__file__))


def esc(t):
    return html.escape(str(t), quote=True)


def rich(t):
    """`код` → <code>, **жирный** → <b>, \n → <br>."""
    t = esc(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    return t.replace("\n", "<br>")


# ---------------------------------------------------------------- примитивы
def text(x, y, t, size=16, anchor="middle", color=INK, weight=400, mono=False, rot=0, italic=False):
    fam = "JetBrains Mono, DejaVu Sans Mono, monospace" if mono else "Pangolin, sans-serif"
    tr = f' transform="rotate({rot} {x} {y})"' if rot else ""
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" '
            f'font-weight="{weight}" font-family="{fam}"{tr}{st}>{esc(t)}</text>')


def arrow(x1, y1, x2, y2, color="dark", w=2.6, dash=False, curve=0):
    marker = {"dark": "ah", "red": "ahr", "blue": "ahb", "green": "ahg", "grey": "ahq"}[color]
    stroke = {"dark": "#334155", "red": "#dc2626", "blue": "#4f46e5", "green": "#059669", "grey": "#94a3b8"}[color]
    d = f"M {x1} {y1} L {x2} {y2}"
    if curve:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - curve
        d = f"M {x1} {y1} Q {mx} {my} {x2} {y2}"
    da = ' stroke-dasharray="6 5"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" '
            f'stroke-linecap="round"{da} marker-end="url(#{marker})"/>')


def node(x, y, val, w=56, h=32, hl=False, red=False, ghost=False, cross=False, fill=None, size=15):
    """Узел [значение|•]. x,y — левый верхний угол."""
    stroke = "#dc2626" if red else "#4f46e5"
    bg = fill or ("#4f46e5" if hl else ("#fee2e2" if red else "#ffffff"))
    tc = "#ffffff" if hl else "#1e1b4b"
    op = ' opacity="0.45"' if ghost else ""
    dash = ' stroke-dasharray="5 4"' if ghost else ""
    s = [f'<g{op}>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{bg}" stroke="{stroke}" stroke-width="2.5"{dash}/>',
         f'<line x1="{x + w - 18}" y1="{y}" x2="{x + w - 18}" y2="{y + h}" stroke="{stroke}" stroke-width="2"/>',
         text(x + (w - 18) / 2, y + h / 2 + size * 0.36, val, size, color=tc, weight=700, mono=True),
         f'<circle cx="{x + w - 9}" cy="{y + h / 2}" r="3.6" fill="{tc if hl else stroke}"/>',
         '</g>']
    if cross:
        s.append(f'<path d="M {x - 4} {y - 4} L {x + w + 4} {y + h + 4} M {x + w + 4} {y - 4} L {x - 4} {y + h + 4}" '
                 f'stroke="#dc2626" stroke-width="4" stroke-linecap="round"/>')
    return "".join(s)


def null(x, y, size=13):
    return text(x, y, "NULL", size, anchor="start", color="#64748b", weight=700, mono=True)


def chain(x, y, vals, w=50, h=30, gap=24, head=None, nul=True, hl=(), red=(), ghost=(), cross=(), size=14):
    """Горизонтальная цепочка узлов. Возвращает (svg, x_после_последнего)."""
    s = []
    cx = x
    if head:
        s.append(text(cx, y + h / 2 + 5, head, 14, anchor="start", color="#4f46e5", weight=700, mono=True))
        cx += len(head) * 9 + 6
        s.append(arrow(cx, y + h / 2, cx + gap - 4, y + h / 2))
        cx += gap
    for i, v in enumerate(vals):
        s.append(node(cx, y, v, w, h, hl=i in hl, red=i in red, ghost=i in ghost, cross=i in cross, size=size))
        cx += w
        if i < len(vals) - 1 or nul:
            s.append(arrow(cx - 9, y + h / 2, cx + gap - 4, y + h / 2))
            cx += gap
    if nul:
        s.append(null(cx - 2, y + h / 2 + 5, 12))
        cx += 36
    return "".join(s), cx


def cup(x, ybot, items, w=56, cell=24, label=None, hl_top=True, size=13):
    """Стакан-стек: дно внизу, элементы снизу вверх."""
    hgt = max(len(items), 1) * cell + 12
    s = [f'<path d="M {x} {ybot - hgt - 6} L {x} {ybot} L {x + w} {ybot} L {x + w} {ybot - hgt - 6}" '
         f'fill="#f8fafc" stroke="#475569" stroke-width="3" stroke-linejoin="round"/>']
    for i, it in enumerate(items):
        top = i == len(items) - 1 and hl_top
        yy = ybot - 4 - (i + 1) * cell
        s.append(f'<rect x="{x + 5}" y="{yy}" width="{w - 10}" height="{cell - 3}" rx="5" '
                 f'fill="{"#4f46e5" if top else "#fff"}" stroke="#4f46e5" stroke-width="2"/>')
        s.append(text(x + w / 2, yy + cell / 2 + 3, it, size, color="#fff" if top else "#1e1b4b", weight=700, mono=True))
    if label is not None:
        s.append(text(x + w / 2, ybot + 20, label, 16, color="#4f46e5", weight=700, mono=True))
    return "".join(s)


def paper(x, y, w, h, lines, size=13, mono=True, rot=0):
    cx, cy = x + w / 2, y + h / 2
    s = [f'<g transform="rotate({rot} {cx} {cy})">',
         f'<path d="M {x} {y} L {x + w - 16} {y} L {x + w} {y + 16} L {x + w} {y + h} L {x} {y + h} Z" '
         f'fill="#fffdf5" stroke="{INK}" stroke-width="2.5"/>',
         f'<path d="M {x + w - 16} {y} L {x + w - 16} {y + 16} L {x + w} {y + 16}" fill="#e7e5e4" stroke="{INK}" stroke-width="2"/>']
    for i, ln in enumerate(lines):
        s.append(text(x + 12, y + 24 + i * (size + 7), ln, size, anchor="start", mono=mono, weight=600))
    s.append("</g>")
    return "".join(s)


def board(x, y, w, h, lines, size=14, mono=False, title=None):
    """Школьная доска."""
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#14532d" stroke="#78350f" stroke-width="7"/>']
    yy = y + 26
    if title:
        s.append(text(x + w / 2, yy, title, size + 2, color="#fef08a", weight=700))
        yy += size + 10
    for ln in lines:
        s.append(text(x + 14, yy, ln, size, anchor="start", color="#f0fdf4", mono=mono))
        yy += size + 8
    return "".join(s)


def stopwatch(x, y, r=26):
    return (f'<rect x="{x - 5}" y="{y - r - 12}" width="10" height="9" rx="2" fill="{INK}"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="4"/>'
            f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y - r + 7}" stroke="#dc2626" stroke-width="3" stroke-linecap="round"/>'
            f'<line x1="{x}" y1="{y}" x2="{x + r * 0.5}" y2="{y + 4}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y}" r="3" fill="{INK}"/>')


def floor(W, y=340, color="#e2e8f0"):
    return f'<rect x="0" y="{y}" width="{W}" height="60" fill="{color}"/>'


def sparkle(x, y, s=1, color="#f59e0b"):
    return (f'<path transform="translate({x} {y}) scale({s})" d="M 0 -12 L 3 -3 L 12 0 L 3 3 L 0 12 L -3 3 L -12 0 L -3 -3 Z" '
            f'fill="{color}"/>')


def motion(x, y, n=3, length=24, gap=9, color="#94a3b8"):
    return "".join(f'<line x1="{x}" y1="{y + i * gap}" x2="{x - length}" y2="{y + i * gap}" stroke="{color}" '
                   f'stroke-width="3" stroke-linecap="round"/>' for i in range(n))


# ---------------------------------------------------------------- персонажи
def _eyes(xl, xr, y, mood, look, rx=10, ry=12):
    lx, ly = look
    s = []
    if mood == "dizzy":
        for ex in (xl, xr):
            s.append(f'<path d="M {ex - 7} {y - 7} L {ex + 7} {y + 7} M {ex + 7} {y - 7} L {ex - 7} {y + 7}" '
                     f'stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        return "".join(s)
    if mood == "proud":
        for ex in (xl, xr):
            s.append(f'<path d="M {ex - 8} {y + 2} Q {ex} {y - 8} {ex + 8} {y + 2}" fill="none" stroke="{INK}" '
                     f'stroke-width="3" stroke-linecap="round"/>')
        return "".join(s)
    pr = 3 if mood == "shock" else 4.6
    for ex in (xl, xr):
        s.append(f'<ellipse cx="{ex}" cy="{y}" rx="{rx}" ry="{ry}" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
        s.append(f'<circle cx="{ex + lx * 4}" cy="{y + ly * 4 + 1}" r="{pr}" fill="{INK}"/>')
        s.append(f'<circle cx="{ex + lx * 4 + 1.5}" cy="{y + ly * 4 - 1}" r="1.3" fill="#fff"/>')
    return "".join(s)


def _brows(xl, xr, y, mood):
    if mood in ("worried", "sad"):
        return (f'<path d="M {xl - 9} {y + 1} L {xl + 6} {y - 5}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
                f'<path d="M {xr + 9} {y + 1} L {xr - 6} {y - 5}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    if mood == "shock":
        return (f'<path d="M {xl - 8} {y - 6} Q {xl} {y - 12} {xl + 8} {y - 6}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
                f'<path d="M {xr - 8} {y - 6} Q {xr} {y - 12} {xr + 8} {y - 6}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    if mood in ("angry", "grumpy"):
        return (f'<path d="M {xl - 9} {y - 5} L {xl + 7} {y + 1}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
                f'<path d="M {xr + 9} {y - 5} L {xr - 7} {y + 1}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    if mood == "think":
        return (f'<path d="M {xl - 8} {y - 4} L {xl + 7} {y - 4}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
                f'<path d="M {xr - 8} {y - 8} Q {xr} {y - 13} {xr + 8} {y - 8}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    return ""


def _mouth(y, mood, k=1.0):
    if mood in ("happy", "think_ok"):
        return f'<path d="M {-12 * k} {y} Q 0 {y + 11 * k} {12 * k} {y}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    if mood in ("proud", "grin", "laugh"):
        return (f'<path d="M {-15 * k} {y - 2} Q 0 {y + 18 * k} {15 * k} {y - 2} Z" fill="#7f1d1d" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
                f'<path d="M {-7 * k} {y + 7 * k} Q 0 {y + 3 * k} {7 * k} {y + 7 * k} Q 0 {y + 12 * k} {-7 * k} {y + 7 * k}" fill="#f87171"/>')
    if mood == "shock":
        return f'<ellipse cx="0" cy="{y + 4}" rx="{7 * k}" ry="{9 * k}" fill="#7f1d1d" stroke="{INK}" stroke-width="2.5"/>'
    if mood in ("worried", "dizzy"):
        return (f'<path d="M {-13 * k} {y + 4} q {4 * k} {-5 * k} {8 * k} 0 q {4 * k} {5 * k} {9 * k} 0 q {3 * k} {-4 * k} {6 * k} 0" '
                f'fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    if mood == "sad":
        return f'<path d="M {-11 * k} {y + 7} Q 0 {y - 3} {11 * k} {y + 7}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    if mood in ("think", "grumpy", "angry"):
        return f'<path d="M {-9 * k} {y + 4} L {9 * k} {y + 2}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    return f'<path d="M -10 {y} Q 0 {y + 9} 10 {y}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'


def steam(x, y, n=3):
    s = []
    for i in range(n):
        dx = (i - (n - 1) / 2) * 16
        s.append(f'<path d="M {x + dx} {y} q -8 -10 0 -18 q 8 -8 0 -18" fill="none" stroke="#94a3b8" '
                 f'stroke-width="4" stroke-linecap="round" opacity="0.85"/>')
    return "".join(s)


def teapot(x, y, s=1.0, mood="happy", flip=False, look=(1, 0), color="#7dd3fc", hold=None, sweat=None):
    """Чайник: (x,y) — середина «подошвы». Носик смотрит вправо (flip — влево)."""
    sx = -s if flip else s
    g = [f'<g transform="translate({x} {y}) scale({sx} {s})">']
    # ручка
    g.append(f'<path d="M -42 -72 C -86 -78 -86 -22 -44 -28" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>')
    g.append(f'<path d="M -42 -72 C -86 -78 -86 -22 -44 -28" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round"/>')
    # носик
    g.append(f'<path d="M 38 -56 Q 64 -58 78 -88 L 90 -83 Q 78 -40 44 -24 Z" fill="{color}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    # ножки
    g.append(f'<ellipse cx="-22" cy="-4" rx="12" ry="5" fill="{INK}"/><ellipse cx="22" cy="-4" rx="12" ry="5" fill="{INK}"/>')
    # тело
    g.append(f'<ellipse cx="0" cy="-50" rx="52" ry="46" fill="{color}" stroke="{INK}" stroke-width="3"/>')
    g.append('<ellipse cx="-25" cy="-74" rx="11" ry="6" fill="#fff" opacity="0.65" transform="rotate(-25 -25 -74)"/>')
    # крышка
    g.append(f'<path d="M -30 -91 Q 0 -110 30 -91 Z" fill="{color}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    g.append(f'<circle cx="0" cy="-106" r="7" fill="#38bdf8" stroke="{INK}" stroke-width="3"/>')
    # лицо
    g.append(_brows(-16, 16, -74, mood))
    g.append(_eyes(-16, 16, -58, mood, look))
    if mood not in ("shock", "dizzy"):
        g.append('<ellipse cx="-31" cy="-40" rx="7" ry="4" fill="#f9a8d4" opacity="0.8"/>'
                 '<ellipse cx="31" cy="-40" rx="7" ry="4" fill="#f9a8d4" opacity="0.8"/>')
    g.append(_mouth(-36, mood))
    if mood == "worried" or sweat:
        g.append(f'<path d="M 44 -86 q 6 10 0 14 q -6 -4 0 -14 Z" fill="#93c5fd" stroke="{INK}" stroke-width="1.5"/>')
    if hold:
        g.append(hold)
    g.append("</g>")
    if mood == "proud":
        g.append(steam(x + (-1 if flip else 1) * 84 * s, y - 92 * s))
    if mood == "dizzy":
        g.append(f'<path d="M {x - 30 * s} {y - 128 * s} q 30 -16 60 0 q -30 16 -60 0" fill="none" stroke="#f59e0b" stroke-width="3"/>'
                 + sparkle(x - 34 * s, y - 132 * s, 0.6) + sparkle(x + 34 * s, y - 124 * s, 0.6))
    return "".join(g)


def uzel(x, y, s=1.0, mood="happy", val="42", point=None, look=(0, 0), cap=True, color="#fde68a", hold=None):
    """Узелок-наставник: узел с отсеками Value | Next. (x,y) — середина ступней."""
    g = [f'<g transform="translate({x} {y}) scale({s})">']
    # ноги
    g.append(f'<path d="M -16 -24 L -18 -4 M 16 -24 L 18 -4" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
    g.append(f'<ellipse cx="-22" cy="-3" rx="11" ry="5" fill="{INK}"/><ellipse cx="22" cy="-3" rx="11" ry="5" fill="{INK}"/>')
    # руки
    arms = {"none": ((-56, -44), (56, -44)), None: ((-56, -44), (56, -44)),
            "right": ((-56, -44), (78, -84)), "left": ((-78, -84), (56, -44)),
            "up": ((-56, -44), (60, -128)), "both": ((-74, -108), (74, -108)),
            "rightlow": ((-56, -44), (80, -60)), "leftlow": ((-80, -60), (56, -44))}[point]
    for (hx, hy), sx in zip(arms, (-1, 1)):
        g.append(f'<path d="M {sx * 40} -70 Q {sx * 52 + hx * 0.1} {(hy - 70) / 2 - 10} {hx} {hy}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
        g.append(f'<circle cx="{hx}" cy="{hy}" r="6.5" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
    # тело
    g.append(f'<rect x="-42" y="-124" width="84" height="102" rx="15" fill="{color}" stroke="{INK}" stroke-width="3"/>')
    g.append(f'<line x1="-42" y1="-64" x2="42" y2="-64" stroke="{INK}" stroke-width="2.5"/>')
    g.append(f'<line x1="12" y1="-64" x2="12" y2="-22" stroke="{INK}" stroke-width="2.5"/>')
    g.append(text(-15, -36, val, 18 if len(str(val)) < 4 else 13, color="#1e1b4b", weight=700, mono=True))
    g.append(f'<circle cx="27" cy="-43" r="5.5" fill="{INK}"/>')
    # лицо
    g.append(_brows(-15, 15, -112, mood))
    g.append(_eyes(-15, 15, -96, mood, look, rx=8, ry=9))
    if mood not in ("dizzy", "proud"):
        g.append(f'<circle cx="-15" cy="-96" r="12" fill="none" stroke="{INK}" stroke-width="2"/>'
                 f'<circle cx="15" cy="-96" r="12" fill="none" stroke="{INK}" stroke-width="2"/>'
                 f'<path d="M -3 -97 Q 0 -100 3 -97" fill="none" stroke="{INK}" stroke-width="2"/>')
    g.append(_mouth(-78, mood, 0.8))
    if cap:
        g.append(f'<path d="M -20 -126 L -20 -134 L 20 -134 L 20 -126 Z" fill="{INK}"/>')
        g.append(f'<path d="M -40 -136 L 0 -150 L 40 -136 L 0 -122 Z" fill="{INK}"/>')
        g.append('<path d="M 0 -138 L 30 -134 L 33 -114" fill="none" stroke="#f59e0b" stroke-width="2.5"/>'
                 '<circle cx="33" cy="-112" r="4" fill="#f59e0b"/>')
    if hold:
        g.append(hold)
    g.append("</g>")
    return "".join(g)


def gc(x, y, s=1.0, mood="grumpy", label="GC", broom=True, flip=False):
    """Сборщик мусора — робот с метлой."""
    sx = -s if flip else s
    g = [f'<g transform="translate({x} {y}) scale({sx} {s})">']
    if broom:
        g.append('<line x1="66" y1="-128" x2="50" y2="-22" stroke="#92400e" stroke-width="6" stroke-linecap="round"/>')
        g.append(f'<path d="M 36 -24 L 64 -24 L 70 0 L 30 0 Z" fill="#fbbf24" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
    g.append(f'<circle cx="-24" cy="-12" r="12" fill="{INK}"/><circle cx="24" cy="-12" r="12" fill="{INK}"/>')
    g.append('<circle cx="-24" cy="-12" r="4" fill="#9ca3af"/><circle cx="24" cy="-12" r="4" fill="#9ca3af"/>')
    g.append(f'<rect x="-40" y="-80" width="80" height="62" rx="12" fill="#9ca3af" stroke="{INK}" stroke-width="3"/>')
    g.append(f'<path d="M 40 -60 Q 58 -62 56 -78" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
    g.append(f'<rect x="-28" y="-114" width="56" height="36" rx="9" fill="#d1d5db" stroke="{INK}" stroke-width="3"/>')
    g.append('<rect x="-21" y="-105" width="42" height="16" rx="8" fill="#0f172a"/>')
    if mood == "happy":
        g.append('<path d="M -14 -95 q 5 -6 10 0 M 4 -95 q 5 -6 10 0" fill="none" stroke="#34d399" stroke-width="3" stroke-linecap="round"/>')
    else:
        g.append('<rect x="-15" y="-100" width="10" height="5" rx="2" fill="#34d399"/><rect x="5" y="-100" width="10" height="5" rx="2" fill="#34d399"/>')
    g.append(f'<line x1="0" y1="-114" x2="0" y2="-128" stroke="{INK}" stroke-width="3"/><circle cx="0" cy="-131" r="5" fill="#ef4444" stroke="{INK}" stroke-width="2"/>')
    g.append(f'<g transform="scale({1 if not flip else -1} 1)">' + text(0 if not flip else 0, -42, label, 20, color="#111827", weight=700, mono=True) + "</g>")
    g.append("</g>")
    return "".join(g)


def bin_(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M -26 -58 L 26 -58 L 20 0 L -20 0 Z" fill="#64748b" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
            f'<rect x="-30" y="-66" width="60" height="9" rx="3" fill="#475569" stroke="{INK}" stroke-width="2.5"/>'
            f'<path d="M -10 -48 L -8 -10 M 0 -48 L 0 -10 M 10 -48 L 8 -10" stroke="#334155" stroke-width="3"/></g>')


def laptop(x, y, s=1.0, screen=("ПЗ №3",)):
    g = [f'<g transform="translate({x} {y}) scale({s})">',
         f'<rect x="-60" y="-86" width="120" height="78" rx="6" fill="#334155" stroke="{INK}" stroke-width="3"/>',
         '<rect x="-52" y="-79" width="104" height="64" rx="3" fill="#e0e7ff"/>',
         f'<path d="M -74 -8 L 74 -8 L 82 2 L -82 2 Z" fill="#94a3b8" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>']
    for i, ln in enumerate(screen):
        g.append(text(0, -58 + i * 16, ln, 13, color="#312e81", weight=700, mono=True))
    g.append("</g>")
    return "".join(g)


def desk(x1, x2, y):
    return (f'<rect x="{x1}" y="{y}" width="{x2 - x1}" height="12" rx="3" fill="#b45309" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="{x1 + 12}" y="{y + 12}" width="10" height="{360 - y}" fill="#92400e"/>'
            f'<rect x="{x2 - 22}" y="{y + 12}" width="10" height="{360 - y}" fill="#92400e"/>')


def tree(nodes, edges, r=16, hl=(), size=15):
    """nodes: {имя: (x, y)}; edges: [(a, b)]."""
    s = []
    for a, b in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#475569" stroke-width="2.5"/>')
    for k, (x, y) in nodes.items():
        on = k in hl
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{"#4f46e5" if on else "#fff"}" stroke="#4f46e5" stroke-width="2.5"/>')
        s.append(text(x, y + size * 0.36, k, size, color="#fff" if on else "#1e1b4b", weight=700, mono=True))
    return "".join(s)


# ---------------------------------------------------------------- кадры и страницы
class Panel:
    def __init__(self, w=1, h=1, bg="#ffffff"):
        self.w, self.h, self.bg = w, h, bg
        self.W = W1 if w == 1 else W2
        self.H = {1: H1, 2: H2, 3: 1127}[h]
        self.art = []
        self.over = []

    def add(self, *svg):
        self.art.extend(svg)
        return self

    def _box(self, cls, x, y, w, t, extra=""):
        st = f"left:{x / self.W * 100:.2f}%;top:{y / self.H * 100:.2f}%;width:{w / self.W * 100:.2f}%;{extra}"
        self.over.append(f'<div class="{cls}" style="{st}">{rich(t)}</div>')
        return self

    def say(self, x, y, w, t, tail="dl", kind="", extra=""):
        """Реплика. tail: dl, dr, d, ul, ur, l, r, none. kind: '' | think | shout | whisper."""
        return self._box(f"b {tail} {kind}".strip(), x, y, w, t, extra)

    def cap(self, x, y, w, t, extra=""):
        return self._box("cap", x, y, w, t, extra)

    def html(self):
        span = []
        if self.w == 2:
            span.append("grid-column: span 2")
        if self.h > 1:
            span.append(f"grid-row: span {self.h}")
        return (f'<div class="panel" style="{";".join(span)};background:{self.bg}">'
                f'<svg viewBox="0 0 {self.W} {self.H}" preserveAspectRatio="xMidYMid meet">{"".join(self.art)}</svg>'
                f'{"".join(self.over)}</div>')


def page(num, title, panels):
    head = f'<div class="ptitle"><span class="num">{esc(num)}</span>{esc(title)}</div>' if title else ""
    return f'<section class="page">{head}<div class="grid">{"".join(p.html() for p in panels)}</div></section>'


DEFS = """<svg width="0" height="0" style="position:absolute"><defs>
<marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#334155"/></marker>
<marker id="ahr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#dc2626"/></marker>
<marker id="ahb" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#4f46e5"/></marker>
<marker id="ahg" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#059669"/></marker>
<marker id="ahq" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#94a3b8"/></marker>
</defs></svg>"""


def font_face(name, file, weight=400, rng=None):
    data = base64.b64encode(open(os.path.join(HERE, file), "rb").read()).decode()
    ur = f"unicode-range:{rng};" if rng else ""
    return (f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{data}) format('woff2');"
            f"font-weight:{weight};{ur}}}")


CSS = """
@page { size: A4; margin: 10mm; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: 'Pangolin', sans-serif; color: #1f2937; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 190mm; height: 277mm; break-after: page; display: flex; flex-direction: column; overflow: hidden; }
.ptitle { height: 12mm; margin-bottom: 3mm; display: flex; align-items: center; gap: 10px;
          font-family: 'Caveat', 'Pangolin', sans-serif; font-weight: 700; font-size: 30px; color: #312e81;
          border-bottom: 3px solid #1f2937; }
.ptitle .num { background: #1f2937; color: #fde68a; font-family: 'Pangolin'; font-weight: 400; font-size: 15px;
               padding: 3px 10px; border-radius: 4px; transform: rotate(-2deg); }
.grid { flex: 1; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: repeat(3, 1fr); gap: 4mm; }
.panel { position: relative; border: 3px solid #1f2937; border-radius: 4px; overflow: hidden; }
.panel svg { position: absolute; inset: 0; width: 100%; height: 100%; }
.b, .cap { position: absolute; font-size: 12.6px; line-height: 1.28; z-index: 2; }
.b { background: #fff; border: 2.2px solid #1f2937; border-radius: 16px; padding: 6px 9px; text-align: center; }
.b::before, .b::after { content: ""; position: absolute; border-style: solid; }
.b.dl::before { left: 16%; bottom: -15px; border-width: 15px 6px 0 8px; border-color: #1f2937 transparent transparent transparent; }
.b.dl::after  { left: calc(16% + 2.6px); bottom: -10px; border-width: 11px 3.5px 0 5px; border-color: #fff transparent transparent transparent; }
.b.dr::before { right: 16%; bottom: -15px; border-width: 15px 8px 0 6px; border-color: #1f2937 transparent transparent transparent; }
.b.dr::after  { right: calc(16% + 2.6px); bottom: -10px; border-width: 11px 5px 0 3.5px; border-color: #fff transparent transparent transparent; }
.b.d::before  { left: calc(50% - 7px); bottom: -15px; border-width: 15px 7px 0 7px; border-color: #1f2937 transparent transparent transparent; }
.b.d::after   { left: calc(50% - 4.5px); bottom: -10px; border-width: 11px 4.5px 0 4.5px; border-color: #fff transparent transparent transparent; }
.b.ul::before { left: 16%; top: -15px; border-width: 0 6px 15px 8px; border-color: transparent transparent #1f2937 transparent; }
.b.ul::after  { left: calc(16% + 2.6px); top: -10px; border-width: 0 3.5px 11px 5px; border-color: transparent transparent #fff transparent; }
.b.ur::before { right: 16%; top: -15px; border-width: 0 8px 15px 6px; border-color: transparent transparent #1f2937 transparent; }
.b.ur::after  { right: calc(16% + 2.6px); top: -10px; border-width: 0 5px 11px 3.5px; border-color: transparent transparent #fff transparent; }
.b.l::before  { left: -15px; top: calc(50% - 7px); border-width: 7px 15px 7px 0; border-color: transparent #1f2937 transparent transparent; }
.b.l::after   { left: -10px; top: calc(50% - 4.5px); border-width: 4.5px 11px 4.5px 0; border-color: transparent #fff transparent transparent; }
.b.r::before  { right: -15px; top: calc(50% - 7px); border-width: 7px 0 7px 15px; border-color: transparent transparent transparent #1f2937; }
.b.r::after   { right: -10px; top: calc(50% - 4.5px); border-width: 4.5px 0 4.5px 11px; border-color: transparent transparent transparent #fff; }
.b.none::before, .b.none::after { display: none; }
.b.think { border-style: dashed; border-radius: 40px; background: #f8fafc; }
.b.think::after { border-color: transparent !important; }
.b.shout { background: #fef08a; border-width: 3px; font-size: 15px; border-radius: 6px; transform: rotate(-2deg); }
.b.shout.dl::after, .b.shout.dr::after, .b.shout.d::after { border-top-color: #fef08a; }
.b.shout.ul::after, .b.shout.ur::after { border-bottom-color: #fef08a; }
.b.shout.l::after { border-right-color: #fef08a; } .b.shout.r::after { border-left-color: #fef08a; }
.b.whisper { font-size: 11px; color: #475569; }
.cap { background: #fef3c7; border: 2px solid #1f2937; padding: 4px 8px; text-align: left; font-size: 12px; box-shadow: 2px 2px 0 #1f2937; }
code { font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 0.86em; background: #eef2ff; color: #312e81; padding: 0 3px; border-radius: 3px; white-space: nowrap; }
b { color: #111827; }
"""


def document(pages, title):
    fonts = (font_face("Pangolin", "pangolin-cyrillic-400-normal.woff2", rng="U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1")
             + font_face("Pangolin", "pangolin-latin-400-normal.woff2")
             + font_face("Caveat", "caveat-cyrillic-700-normal.woff2", 700, rng="U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1")
             + font_face("Caveat", "caveat-latin-700-normal.woff2", 700))
    return (f'<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>{esc(title)}</title>'
            f'<style>{fonts}{CSS}</style></head><body>{DEFS}{"".join(pages)}</body></html>')
