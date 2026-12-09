"""Аниме-персонажи (чиби) в SVG. Начало координат — между ступнями, рост ≈ 165 при s=1."""
from lib import text, INK

SKIN = "#ffe3d0"
SKIN_SH = "#f7c6ad"
LINE = "#2b2233"

CHARS = {
    # Ти-тян: студентка, заколки-чайники, хвостики
    "ti": dict(hair="#f39a4a", hair_sh="#d9772c", eye="#0f9488", eye_dk="#0b5f59",
               top="#ffffff", collar="#2c4a9a", ribbon="#e11d48", bottom="#2c4a9a", shoes="#4a2c22"),
    # Нод-сэмпай: наставник в очках и халате
    "nod": dict(hair="#3d3f99", hair_sh="#2a2b70", eye="#d97706", eye_dk="#92400e",
                top="#f8fafc", collar="#cbd5e1", ribbon="#4f46e5", bottom="#334155", shoes="#1f2937"),
    # Гоми-тян: горничная-сборщица мусора
    "gomi": dict(hair="#c9c3e6", hair_sh="#a59ccf", eye="#16a34a", eye_dk="#14532d",
                 top="#1f2937", collar="#ffffff", ribbon="#ffffff", bottom="#1f2937", shoes="#111827"),
}


def _stroke(d, color, w, outline=True, cap="round"):
    s = ""
    if outline:
        s += f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="{w + 3.2}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
    s += f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
    return s


def _eye(cx, cy, c, mood, look, side):
    lx, ly = look
    if mood in ("joy", "laugh"):
        return (f'<path d="M {cx - 9} {cy + 3} Q {cx} {cy - 9} {cx + 9} {cy + 3}" fill="none" stroke="{LINE}" '
                f'stroke-width="3.6" stroke-linecap="round"/>')
    if mood == "dizzy":
        return (f'<path d="M {cx} {cy} m -1 0 a 2 2 0 1 1 3 1 a 5 5 0 1 1 -7 -3 a 8 8 0 1 1 11 6" fill="none" '
                f'stroke="{LINE}" stroke-width="2.2" stroke-linecap="round"/>')
    if mood == "cry":
        return (f'<path d="M {cx + side * 8} {cy - 7} L {cx - side * 6} {cy} L {cx + side * 8} {cy + 7}" fill="none" stroke="{LINE}" '
                f'stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M {cx - 3} {cy + 9} q -4 14 1 26 q 6 -10 3 -26 Z" fill="#7dd3fc" opacity="0.9"/>')
    s = []
    rx, ry = 9.5, 12.5
    s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#fff"/>')
    if mood == "shock":
        s.append(f'<circle cx="{cx}" cy="{cy + 1}" r="3.2" fill="{c["eye_dk"]}"/>')
    else:
        ix, iy = cx + lx * 2.6, cy + 1.5 + ly * 2.6
        s.append(f'<ellipse cx="{ix}" cy="{iy}" rx="7.6" ry="10.6" fill="{c["eye"]}"/>')
        s.append(f'<ellipse cx="{ix}" cy="{iy - 4}" rx="7.6" ry="6" fill="{c["eye_dk"]}" opacity="0.55"/>')
        s.append(f'<ellipse cx="{ix}" cy="{iy + 0.5}" rx="3.6" ry="5.4" fill="{LINE}"/>')
        s.append(f'<circle cx="{ix - 3}" cy="{iy - 4.5}" r="3.3" fill="#fff"/>')
        s.append(f'<circle cx="{ix + 3}" cy="{iy + 4.5}" r="1.6" fill="#fff"/>')
    # верхнее веко с ресницами
    lid_y = cy - ry + 1
    if mood in ("smug", "proud"):
        s.append(f'<path d="M {cx - rx - 1} {cy - 2} L {cx + rx + 1} {cy - 3}" stroke="{LINE}" stroke-width="4" stroke-linecap="round"/>'
                 f'<path d="M {cx - rx} {cy - 12} L {cx + rx} {cy - 12} L {cx + rx} {cy - 3} L {cx - rx} {cy - 2} Z" fill="{SKIN}"/>')
    else:
        s.append(f'<path d="M {cx - rx - 2} {lid_y + 4} Q {cx} {lid_y - 4} {cx + rx + 2} {lid_y + 3}" fill="none" '
                 f'stroke="{LINE}" stroke-width="4" stroke-linecap="round"/>')
        fx = cx + side * (rx + 2)
        s.append(f'<path d="M {fx} {lid_y + 3.5} l {side * 4} -3" stroke="{LINE}" stroke-width="2.6" stroke-linecap="round"/>')
    s.append(f'<path d="M {cx - 5} {cy + ry + 1} Q {cx} {cy + ry + 2.5} {cx + 5} {cy + ry + 1}" fill="none" stroke="{LINE}" stroke-width="1.6" stroke-linecap="round"/>')
    return "".join(s)


def _brows(mood):
    y = -116
    if mood in ("worried", "cry", "sad"):
        return (f'<path d="M -24 {y + 1} L -8 {y - 4}" stroke="{LINE}" stroke-width="2.6" stroke-linecap="round"/>'
                f'<path d="M 24 {y + 1} L 8 {y - 4}" stroke="{LINE}" stroke-width="2.6" stroke-linecap="round"/>')
    if mood == "angry":
        return (f'<path d="M -24 {y - 5} L -8 {y + 1}" stroke="{LINE}" stroke-width="3" stroke-linecap="round"/>'
                f'<path d="M 24 {y - 5} L 8 {y + 1}" stroke="{LINE}" stroke-width="3" stroke-linecap="round"/>')
    if mood == "think":
        return (f'<path d="M -24 {y - 1} L -8 {y - 1}" stroke="{LINE}" stroke-width="2.6" stroke-linecap="round"/>'
                f'<path d="M 8 {y - 4} Q 16 {y - 9} 24 {y - 4}" fill="none" stroke="{LINE}" stroke-width="2.6" stroke-linecap="round"/>')
    if mood == "shock":
        return (f'<path d="M -24 {y - 5} Q -16 {y - 10} -8 {y - 5}" fill="none" stroke="{LINE}" stroke-width="2.6" stroke-linecap="round"/>'
                f'<path d="M 8 {y - 5} Q 16 {y - 10} 24 {y - 5}" fill="none" stroke="{LINE}" stroke-width="2.6" stroke-linecap="round"/>')
    return (f'<path d="M -23 {y - 2} Q -16 {y - 5} -9 {y - 2}" fill="none" stroke="{LINE}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<path d="M 9 {y - 2} Q 16 {y - 5} 23 {y - 2}" fill="none" stroke="{LINE}" stroke-width="2.4" stroke-linecap="round"/>')


def _mouth(mood):
    y = -72
    if mood in ("happy",):
        return f'<path d="M -6 {y} Q 0 {y + 6} 6 {y}" fill="none" stroke="{LINE}" stroke-width="2.4" stroke-linecap="round"/>'
    if mood in ("joy", "laugh", "proud"):
        return (f'<path d="M -8 {y - 2} Q 0 {y - 3} 8 {y - 2} Q 6 {y + 9} 0 {y + 9} Q -6 {y + 9} -8 {y - 2} Z" fill="#b91c1c" stroke="{LINE}" stroke-width="1.8" stroke-linejoin="round"/>'
                f'<path d="M -4 {y + 6} Q 0 {y + 3} 4 {y + 6} Q 0 {y + 9} -4 {y + 6}" fill="#fb7185"/>')
    if mood == "shock":
        return f'<ellipse cx="0" cy="{y + 2}" rx="5" ry="7" fill="#b91c1c" stroke="{LINE}" stroke-width="1.8"/>'
    if mood in ("worried", "dizzy"):
        return (f'<path d="M -8 {y + 1} q 2 -3 4 0 q 2 3 4 0 q 2 -3 4 0 q 2 3 4 0" fill="none" stroke="{LINE}" '
                f'stroke-width="2.2" stroke-linecap="round"/>')
    if mood in ("cry", "sad"):
        return f'<path d="M -7 {y + 4} Q 0 {y - 3} 7 {y + 4}" fill="#b91c1c" stroke="{LINE}" stroke-width="2.2" stroke-linecap="round"/>'
    if mood == "smug":
        return f'<path d="M -6 {y + 1} Q 2 {y + 5} 8 {y - 3}" fill="none" stroke="{LINE}" stroke-width="2.4" stroke-linecap="round"/>'
    if mood == "angry":
        return (f'<path d="M -7 {y + 3} Q 0 {y - 3} 7 {y + 3} Z" fill="#b91c1c" stroke="{LINE}" stroke-width="2"/>'
                f'<path d="M 2 {y} l 2 4 l 2 -3.5" fill="#fff"/>')
    if mood == "think":
        return f'<path d="M -4 {y + 1} L 5 {y}" stroke="{LINE}" stroke-width="2.4" stroke-linecap="round"/>'
    return f'<path d="M -5 {y} Q 0 {y + 4} 5 {y}" fill="none" stroke="{LINE}" stroke-width="2.4" stroke-linecap="round"/>'


def _head(kind, c, mood, look):
    g = []
    # --- волосы сзади
    if kind == "ti":
        for sx in (-1, 1):  # хвостики
            g.append(f'<path d="M {sx * 36} -134 C {sx * 78} -140 {sx * 84} -96 {sx * 66} -62 C {sx * 60} -48 {sx * 70} -40 {sx * 62} -30 '
                     f'C {sx * 52} -44 {sx * 44} -60 {sx * 50} -84 C {sx * 54} -104 {sx * 44} -118 {sx * 34} -120 Z" '
                     f'fill="{c["hair"]}" stroke="{LINE}" stroke-width="2.6" stroke-linejoin="round"/>')
        g.append(f'<path d="M -46 -112 C -50 -160 50 -160 46 -112 L 44 -78 L -44 -78 Z" fill="{c["hair_sh"]}" stroke="{LINE}" stroke-width="2.6"/>')
    elif kind == "nod":
        g.append(f'<path d="M -46 -100 L -52 -128 L -40 -134 L -44 -152 L -24 -150 L -18 -166 L 0 -156 L 18 -168 L 26 -150 '
                 f'L 46 -154 L 42 -134 L 54 -126 L 46 -100 Z" fill="{c["hair_sh"]}" stroke="{LINE}" stroke-width="2.6" stroke-linejoin="round"/>')
    else:
        g.append(f'<path d="M -48 -110 C -52 -162 52 -162 48 -110 L 50 -72 Q 40 -66 34 -74 L -34 -74 Q -40 -66 -50 -72 Z" '
                 f'fill="{c["hair_sh"]}" stroke="{LINE}" stroke-width="2.6" stroke-linejoin="round"/>')
    # --- шея и лицо
    g.append(f'<rect x="-7" y="-66" width="14" height="12" fill="{SKIN_SH}"/>')
    g.append(f'<path d="M -38 -118 C -40 -88 -26 -66 0 -60 C 26 -66 40 -88 38 -118 C 34 -150 -34 -150 -38 -118 Z" '
             f'fill="{SKIN}" stroke="{LINE}" stroke-width="2.6"/>')
    # уши
    g.append(f'<path d="M -38 -104 q -9 2 -6 12 q 3 6 8 4" fill="{SKIN}" stroke="{LINE}" stroke-width="2.2"/>'
             f'<path d="M 38 -104 q 9 2 6 12 q -3 6 -8 4" fill="{SKIN}" stroke="{LINE}" stroke-width="2.2"/>')
    # --- лицо
    g.append(_eye(-16, -95, c, mood, look, -1))
    g.append(_eye(16, -95, c, mood, look, 1))
    if mood not in ("shock", "dizzy"):
        g.append('<ellipse cx="-25" cy="-79" rx="7" ry="3.6" fill="#fb7185" opacity="0.45"/>'
                 '<ellipse cx="25" cy="-79" rx="7" ry="3.6" fill="#fb7185" opacity="0.45"/>')
    g.append(f'<path d="M 0 -84 l -1.5 3" stroke="{LINE}" stroke-width="1.6" stroke-linecap="round"/>')
    g.append(_mouth(mood))
    # --- чёлка
    if kind == "ti":
        g.append(f'<path d="M -46 -108 C -50 -156 50 -158 46 -108 L 40 -112 L 34 -100 L 28 -116 L 18 -104 L 12 -120 L 2 -106 '
                 f'L -6 -122 L -14 -104 L -22 -118 L -30 -102 L -36 -114 Z" fill="{c["hair"]}" stroke="{LINE}" stroke-width="2.6" stroke-linejoin="round"/>')
        for sx in (-1, 1):  # заколки-чайники
            x0 = sx * 38
            g.append(f'<g transform="translate({x0} -134) scale(0.42)">'
                     f'<ellipse cx="0" cy="0" rx="16" ry="13" fill="#7dd3fc" stroke="{LINE}" stroke-width="5"/>'
                     f'<path d="M 12 -4 L 26 -14" stroke="{LINE}" stroke-width="7" stroke-linecap="round"/>'
                     f'<path d="M 12 -4 L 26 -14" stroke="#7dd3fc" stroke-width="3" stroke-linecap="round"/>'
                     f'<circle cx="0" cy="-15" r="4" fill="#38bdf8" stroke="{LINE}" stroke-width="4"/></g>')
    elif kind == "nod":
        g.append(f'<path d="M -46 -104 L -48 -132 L -36 -150 L -12 -156 L 14 -158 L 38 -150 L 48 -130 L 46 -104 L 38 -118 '
                 f'L 32 -100 L 24 -122 L 14 -104 L 6 -126 L -4 -102 L -12 -124 L -22 -104 L -30 -122 L -38 -102 Z" '
                 f'fill="{c["hair"]}" stroke="{LINE}" stroke-width="2.6" stroke-linejoin="round"/>')
        g.append(f'<path d="M 12 -158 L 22 -176 L 26 -156" fill="{c["hair"]}" stroke="{LINE}" stroke-width="2.6" stroke-linejoin="round"/>')
        # очки
        g.append(f'<rect x="-29" y="-108" width="25" height="22" rx="6" fill="#e0f2fe" fill-opacity="0.18" stroke="{LINE}" stroke-width="2.4"/>'
                 f'<rect x="4" y="-108" width="25" height="22" rx="6" fill="#e0f2fe" fill-opacity="0.18" stroke="{LINE}" stroke-width="2.4"/>'
                 f'<path d="M -4 -100 Q 0 -103 4 -100" fill="none" stroke="{LINE}" stroke-width="2.2"/>'
                 f'<path d="M -25 -104 l 6 -2" stroke="#fff" stroke-width="2" opacity="0.9"/>')
    else:
        g.append(f'<path d="M -48 -106 C -52 -158 52 -160 48 -106 L 42 -108 L 34 -100 L 30 -114 L 16 -104 L 10 -118 L -2 -104 '
                 f'L -10 -118 L -20 -104 L -30 -114 L -36 -100 L -42 -108 Z" fill="{c["hair"]}" stroke="{LINE}" stroke-width="2.6" stroke-linejoin="round"/>')
        # ободок горничной
        g.append(f'<path d="M -38 -136 Q 0 -160 38 -136" fill="none" stroke="{LINE}" stroke-width="9" stroke-linecap="round"/>'
                 f'<path d="M -38 -136 Q 0 -160 38 -136" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
                 + "".join(f'<circle cx="{x}" cy="{-146 - (6 - abs(x) / 6)}" r="4.5" fill="#fff" stroke="{LINE}" stroke-width="1.8"/>'
                           for x in (-24, -12, 0, 12, 24)))
    g.append(_brows(mood))
    # эмоциональные значки
    if mood in ("worried", "shock"):
        g.append(f'<path d="M 44 -136 q 9 14 0 20 q -9 -6 0 -20 Z" fill="#bae6fd" stroke="{LINE}" stroke-width="1.8"/>')
    if mood == "shock":
        g.append(f'<path d="M -20 -132 L -20 -120 M -10 -134 L -10 -120 M 0 -135 L 0 -120 M 10 -134 L 10 -120 M 20 -132 L 20 -120" '
                 f'stroke="#6366f1" stroke-width="2" opacity="0.6"/>')
    if mood == "angry":
        g.append(f'<path d="M 30 -146 l 4 6 l 6 -4 M 44 -146 l -4 6 l 6 4" stroke="#dc2626" stroke-width="3" fill="none" stroke-linecap="round"/>')
    return "".join(g)


def _arm(pose_xy, sleeve, c):
    (sx, sy), (hx, hy) = pose_xy
    mx, my = (sx + hx) / 2, (sy + hy) / 2 + 4
    d = f"M {sx} {sy} Q {mx} {my} {hx} {hy}"
    return _stroke(d, sleeve, 11) + f'<circle cx="{hx}" cy="{hy}" r="6.5" fill="{SKIN}" stroke="{LINE}" stroke-width="2.2"/>'


POSES = {
    "down": ((-30, -12), (30, -12)),
    "wave": ((-30, -12), (56, -100)),
    "point": ((-30, -12), (54, -54)),
    "pointup": ((-30, -12), (40, -104)),
    "cheer": ((-40, -98), (40, -98)),
    "think": ((-30, -12), (10, -66)),
    "hips": ((-30, -30), (30, -30)),
    "shrug": ((-48, -56), (48, -56)),
    "hold": ((-22, -26), (22, -26)),
    "fist": ((-30, -12), (30, -88)),
}


def chara(kind, x, y, s=1.0, mood="happy", pose="down", flip=False, look=(0, 0), badge="42", prop=None):
    """Персонаж. kind: ti | nod | gomi. prop: svg, рисуется в локальных координатах (рука — POSES)."""
    c = CHARS[kind]
    sx = -s if flip else s
    g = [f'<g transform="translate({x} {y}) scale({sx} {s})">']
    g.append(f'<ellipse cx="0" cy="0" rx="34" ry="6" fill="#000" opacity="0.12"/>')
    left, right = POSES[pose]
    sl, sr = (-20, -50), (20, -50)
    # ноги и обувь
    if kind == "nod":
        g.append(f'<path d="M -16 -26 L -14 -6 M 14 -26 L 14 -6" stroke="{LINE}" stroke-width="15" stroke-linecap="round"/>'
                 f'<path d="M -16 -26 L -14 -6 M 14 -26 L 14 -6" stroke="{c["bottom"]}" stroke-width="11" stroke-linecap="round"/>')
    else:
        g.append(f'<path d="M -11 -24 L -12 -6 M 11 -24 L 12 -6" stroke="{LINE}" stroke-width="11" stroke-linecap="round"/>'
                 f'<path d="M -11 -24 L -12 -6 M 11 -24 L 12 -6" stroke="{SKIN}" stroke-width="7" stroke-linecap="round"/>')
        if kind == "ti":
            g.append(f'<path d="M -16 -16 L -7 -16 L -7 -8 L -16 -8 Z M 7 -16 L 16 -16 L 16 -8 L 7 -8 Z" fill="#fff" stroke="{LINE}" stroke-width="1.6"/>')
    g.append(f'<path d="M -24 -1 Q -24 -10 -12 -10 Q -4 -10 -4 -1 Z M 24 -1 Q 24 -10 12 -10 Q 4 -10 4 -1 Z" fill="{c["shoes"]}" stroke="{LINE}" stroke-width="2"/>')
    # задняя рука
    g.append(_arm((sl, left), c["top"] if kind != "gomi" else "#1f2937", c))
    # туловище
    if kind == "ti":
        g.append(f'<path d="M -20 -56 L 20 -56 L 26 -26 L -26 -26 Z" fill="{c["top"]}" stroke="{LINE}" stroke-width="2.6" stroke-linejoin="round"/>')
        g.append(f'<path d="M -20 -56 L 0 -40 L 20 -56 L 24 -46 L 0 -32 L -24 -46 Z" fill="{c["collar"]}" stroke="{LINE}" stroke-width="2.2" stroke-linejoin="round"/>')
        g.append(f'<path d="M 0 -40 l -9 -6 l 0 11 Z M 0 -40 l 9 -6 l 0 11 Z" fill="{c["ribbon"]}" stroke="{LINE}" stroke-width="1.6"/>'
                 f'<circle cx="0" cy="-40" r="3" fill="{c["ribbon"]}" stroke="{LINE}" stroke-width="1.6"/>')
        g.append(f'<path d="M -26 -28 L 26 -28 L 32 -12 L -32 -12 Z" fill="{c["bottom"]}" stroke="{LINE}" stroke-width="2.4" stroke-linejoin="round"/>'
                 f'<path d="M -14 -28 L -16 -12 M 0 -28 L 0 -12 M 14 -28 L 16 -12" stroke="{LINE}" stroke-width="1.4" opacity="0.6"/>')
    elif kind == "nod":
        g.append(f'<path d="M -21 -58 L 21 -58 L 24 -26 L -24 -26 Z" fill="#475569" stroke="{LINE}" stroke-width="2.4" stroke-linejoin="round"/>')
        g.append(f'<path d="M -21 -58 L -8 -58 L 0 -40 L -6 -22 L -28 -22 Z" fill="{c["top"]}" stroke="{LINE}" stroke-width="2.4" stroke-linejoin="round"/>'
                 f'<path d="M 21 -58 L 8 -58 L 0 -40 L 6 -22 L 28 -22 Z" fill="{c["top"]}" stroke="{LINE}" stroke-width="2.4" stroke-linejoin="round"/>')
        g.append(f'<path d="M -5 -58 L 0 -48 L 5 -58" fill="{c["ribbon"]}" stroke="{LINE}" stroke-width="1.6"/>')
    else:
        g.append(f'<path d="M -19 -56 L 19 -56 L 30 -14 L -30 -14 Z" fill="{c["top"]}" stroke="{LINE}" stroke-width="2.6" stroke-linejoin="round"/>')
        g.append(f'<path d="M -12 -48 L 12 -48 L 18 -16 L -18 -16 Z" fill="#fff" stroke="{LINE}" stroke-width="2" stroke-linejoin="round"/>'
                 f'<path d="M -30 -14 q 5 5 10 0 q 5 5 10 0 q 5 5 10 0 q 5 5 10 0 q 5 5 10 0 q 5 5 10 0" fill="#fff" stroke="{LINE}" stroke-width="1.8"/>'
                 f'<path d="M -8 -56 L 0 -50 L 8 -56" fill="#fff" stroke="{LINE}" stroke-width="1.6"/>')
    g.append(_head(kind, c, mood, look))
    # бейджи (текст не зеркалим)
    inv = f' transform="scale({-1 if flip else 1} 1)"'
    if kind == "nod" and badge is not None:
        g.append(f'<g{inv}><rect x="-24" y="-38" width="30" height="13" rx="3" fill="#fde68a" stroke="{LINE}" stroke-width="1.6"/>'
                 f'<line x1="-4" y1="-38" x2="-4" y2="-25" stroke="{LINE}" stroke-width="1.4"/>'
                 + text(-14, -28, badge, 9, weight=700, mono=True) +
                 f'<circle cx="1" cy="-31.5" r="2" fill="{LINE}"/></g>')
    if kind == "gomi":
        g.append(f'<g{inv}>' + text(0, -26, "GC", 10, color="#1f2937", weight=700, mono=True) + "</g>")
    # передняя рука и предмет
    g.append(_arm((sr, right), c["top"] if kind != "gomi" else "#1f2937", c))
    if prop:
        g.append(prop)
    g.append("</g>")
    return "".join(g)


# ----------------------------------------------------------- предметы в руках
def pointer(hand=(54, -54), to=(92, -78)):
    """Указка-стрелка Нод-сэмпая (ссылка Next)."""
    (hx, hy), (tx, ty) = hand, to
    return (f'<line x1="{hx - (tx - hx) * 0.25}" y1="{hy - (ty - hy) * 0.25}" x2="{tx}" y2="{ty}" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>'
            f'<line x1="{hx - (tx - hx) * 0.25}" y1="{hy - (ty - hy) * 0.25}" x2="{tx}" y2="{ty}" stroke="#4f46e5" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="{tx}" cy="{ty}" r="5" fill="#f59e0b" stroke="{LINE}" stroke-width="2"/>')


def broom(hand=(30, -12)):
    hx, hy = hand
    return (f'<line x1="{hx - 10}" y1="{hy - 92}" x2="{hx + 8}" y2="-22" stroke="{LINE}" stroke-width="7" stroke-linecap="round"/>'
            f'<line x1="{hx - 10}" y1="{hy - 92}" x2="{hx + 8}" y2="-22" stroke="#a16207" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M {hx - 6} -26 L {hx + 22} -26 L {hx + 30} 0 L {hx - 10} 0 Z" fill="#facc15" stroke="{LINE}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M {hx + 2} -22 L {hx} -2 M {hx + 12} -22 L {hx + 14} -2" stroke="#a16207" stroke-width="1.6"/>')


def book(hand=(22, -26)):
    hx, hy = hand
    return (f'<path d="M {hx - 30} {hy - 14} L {hx} {hy - 8} L {hx + 30} {hy - 14} L {hx + 30} {hy + 10} L {hx} {hy + 16} L {hx - 30} {hy + 10} Z" '
            f'fill="#e0e7ff" stroke="{LINE}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<line x1="{hx}" y1="{hy - 8}" x2="{hx}" y2="{hy + 16}" stroke="{LINE}" stroke-width="2"/>')


def sparkles(x, y, n=3, r=26, color="#f59e0b"):
    import math
    s = []
    for i in range(n):
        a = math.pi * (0.2 + 0.6 * i / max(n - 1, 1))
        px, py = x + r * math.cos(a) * 1.4, y - r * math.sin(a)
        sz = 0.5 + 0.25 * (i % 2)
        s.append(f'<path transform="translate({px:.1f} {py:.1f}) scale({sz})" d="M 0 -12 L 3 -3 L 12 0 L 3 3 L 0 12 L -3 3 L -12 0 L -3 -3 Z" fill="{color}"/>')
    return "".join(s)


def speedlines(W, H, cx, cy, n=36, color="#e2e8f0"):
    import math
    s = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r1, r2 = 0.42 * max(W, H), 1.2 * max(W, H)
        s.append(f'<line x1="{cx + r1 * math.cos(a):.0f}" y1="{cy + r1 * math.sin(a):.0f}" x2="{cx + r2 * math.cos(a):.0f}" '
                 f'y2="{cy + r2 * math.sin(a):.0f}" stroke="{color}" stroke-width="{3 + (i % 3) * 2}"/>')
    return "".join(s)
