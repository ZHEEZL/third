import math
from story1 import *


# ============================================================== ГЛАВА 9. ГОНКА
def ch_race():
    a = Panel(2, 1, "#f0f9ff")
    a.add(speedlines(W2, 364, 820, 180, 40, "#e0f2fe"), floor(W2, FL, "#bae6fd"),
          '<rect x="760" y="60" width="10" height="270" fill="#1f2937"/>',
          "".join(f'<rect x="{770 + (i % 2) * 14}" y="{60 + (i // 2) * 14}" width="14" height="14" fill="{"#1f2937" if (i + i // 2) % 2 else "#fff"}"/>' for i in range(10)))
    s, _ = chain(250, 130, ["a", "b", "c", "d"], w=46, h=30, gap=20, nul=False)
    cells = "".join(f'<rect x="{250 + i * 34}" y="{236}" width="34" height="30" fill="{"#99f6e4" if i < 5 else "#fff"}" stroke="{INK}" stroke-width="2.4"/>' for i in range(8))
    a.add('<line x1="200" y1="190" x2="760" y2="190" stroke="#fff" stroke-width="4" stroke-dasharray="14 10"/>',
          text(250, 120, "своя очередь (узлы)", 15, anchor="start", weight=700, color="#4f46e5"), s, motion(240, 136, 3, 40),
          text(250, 226, "Queue<T> (кольцевой массив)", 15, anchor="start", weight=700, color="#0f766e"), cells, motion(240, 242, 3, 40),
          TI(100, 0.85, "joy", "cheer"), NOD(690, 0.8, "smug", "pointup", badge="=?"))
    a.cap(14, 8, 420, "Часть 2 задания: сравнить свою очередь со стандартной Queue<T>.")
    a.say(470, 10, 190, "Одни и те же команды — ответы должны совпасть!", "dr")
    b = Panel(1, 1, "#f0fdfa")
    b.add(room(400, wall="#f0fdfa"))
    cx, cy, r = 150, 160, 80
    for i in range(8):
        a0, a1 = i * math.pi / 4 - math.pi / 2, (i + 1) * math.pi / 4 - math.pi / 2
        x0, y0, x1, y1 = cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1), cy + r * math.sin(a1)
        xi0, yi0, xi1, yi1 = cx + 44 * math.cos(a0), cy + 44 * math.sin(a0), cx + 44 * math.cos(a1), cy + 44 * math.sin(a1)
        full = 2 <= i <= 5
        b.add(f'<path d="M {xi0:.1f} {yi0:.1f} L {x0:.1f} {y0:.1f} A {r} {r} 0 0 1 {x1:.1f} {y1:.1f} L {xi1:.1f} {yi1:.1f} A 44 44 0 0 0 {xi0:.1f} {yi0:.1f} Z" '
              f'fill="{"#99f6e4" if full else "#fff"}" stroke="{INK}" stroke-width="2.2"/>')
    b.add(text(150, 166, "кольцо", 15, weight=700, color="#0f766e"), text(262, 140, "← head", 14, anchor="start", mono=True, weight=700),
          text(40, 262, "tail →", 14, anchor="start", mono=True, weight=700), NOD(330, 0.7, "happy", "pointup", badge="[ ]"))
    b.say(10, 268, 260, "Внутри Queue<T> — **кольцевой массив**: дошли до конца — продолжаем с начала.", "r")
    c = Panel(1, 1, "#fefce8")
    c.add(room(400, wall="#fefce8"))
    for i in range(4):
        c.add(f'<rect x="{30 + i * 32}" y="80" width="32" height="30" fill="#99f6e4" stroke="{INK}" stroke-width="2.2"/>')
    c.add(arrow(100, 118, 140, 160, "dark", 3), text(165, 150, "×2", 22, weight=700, color="#dc2626"))
    for i in range(8):
        c.add(f'<rect x="{30 + i * 32}" y="170" width="32" height="30" fill="{"#99f6e4" if i < 4 else "#fff"}" stroke="{INK}" stroke-width="2.2"/>')
    c.add(TI(330, 0.75, "think", "think", flip=True))
    c.cap(14, 10, 370, "Места нет → новый массив вдвое больше, всё копируется. Бывает редко.")
    c.say(14, 230, 250, "Значит, в среднем вставка — O(1)? Это называется **амортизированно**!", "r")
    d = Panel(1, 1, "#fef2f2")
    d.add(room(400, wall="#fef2f2"), "".join(node(30 + (i % 3) * 60, 60 + (i // 3) * 40, "new", 52, 28, ghost=True) for i in range(6)),
          GOMI(290, 1.0, "cry", "down", flip=True))
    d.say(10, 170, 200, "Своя очередь на **каждой** вставке делает new — а убираю потом я! Устала…", "r")
    e = Panel(1, 1, "#f5f3ff")
    e.add(room(400, wall="#f5f3ff"), stopwatch(60, 230, 30), NOD(300, 0.9, "smug", "pointup", badge="O(1)"))
    e.say(10, 10, 300, "Обе — **O(1)**. Разница в константах: массив лежит подряд — процессору удобнее.", "dr")
    e.cap(10, 112, 190, "Замеры: прогрев (JIT), 3 повтора, берём минимум, порядок чередуем.")
    return page("Глава 9", "Своя очередь против Queue<T>", [a, b, c, d, e])


# ============================================================== ГЛАВА 10. ПРИМЕНЕНИЯ
def ch_apps():
    a = Panel(1, 1, "#fdf4ff")
    a.add(room(400, wall="#fdf4ff"), null(8, 108, 11))
    for i, t in enumerate(["Queen", "Muse", "Eagles"]):
        x = 52 + i * 112
        a.add(node(x, 88, t, 78, 30, hl=i == 1, size=12))
        if i < 2:
            a.add(arrow(x + 82, 98, x + 108, 98), arrow(x + 108, 110, x + 82, 110, "blue"))
    a.add(arrow(44, 110, 40, 110, "blue"), text(170, 140, "▶ играет", 13, color="#4f46e5", weight=700),
          TI(110, 0.8, "joy", "wave"), NOD(320, 0.75, "happy", "down", badge="⇄"))
    a.cap(10, 8, 380, "Список → плейлист. Двусвязный: Prev и Next, назад и вперёд за O(1).")
    a.say(180, 178, 140, "Удалить текущий трек — тоже O(1)!", "dr")
    b = Panel(1, 1, "#ecfeff")
    b.add(room(400, wall="#ecfeff"), cup(30, 250, ["owu", "susu", "yandex"], w=86, cell=28, label="Назад"),
          cup(150, 250, [], w=86, cell=28, label="Вперёд"),
          f'<rect x="250" y="80" width="136" height="70" rx="8" fill="#fff" stroke="{INK}" stroke-width="2.5"/>',
          f'<rect x="250" y="80" width="136" height="18" rx="8" fill="#cbd5e1" stroke="{INK}" stroke-width="2.5"/>',
          text(318, 128, "google.com", 13, mono=True, weight=700), TI(320, 0.6, "happy", "down"))
    b.cap(10, 8, 380, "Стек → история браузера: два стека «Назад» и «Вперёд».")
    b.say(240, 160, 150, "Новый переход очищает «Вперёд»!", "dl")
    c = Panel(1, 1, "#fff7ed")
    c.add(room(400, wall="#fff7ed"), text(12, 88, "head", 13, anchor="start", mono=True, weight=700, color="#4f46e5"))
    jobs = [("#2", "#fecaca", "срочно"), ("#4", "#fecaca", "срочно"), ("#1", "#c7d2fe", "обычн."), ("#3", "#e2e8f0", "низкий")]
    for i, (t, col, lab) in enumerate(jobs):
        x = 56 + i * 84
        c.add(f'<rect x="{x}" y="66" width="66" height="44" rx="7" fill="{col}" stroke="{INK}" stroke-width="2.4"/>',
              text(x + 33, 86, t, 15, weight=700, mono=True), text(x + 33, 103, lab, 11, color="#475569"))
        if i < 3:
            c.add(arrow(x + 66, 88, x + 82, 88))
    c.add(GOMI(310, 0.75, "happy", "down", flip=True), TI(90, 0.75, "think", "think"))
    c.cap(10, 8, 380, "Очередь → печать с приоритетами. Срочное встаёт вперёд.")
    c.say(130, 130, 160, "Среди равных — по очереди: в коде `<=`, а не `<`.", "dl")
    d = Panel(1, 1, "#fef2f2")
    d.add(room(400, wall="#fef2f2"), node(30, 90, "#2", 56, 32), arrow(80, 106, 108, 106, "grey", dash=True, curve=-20),
          node(110, 90, "#4", 56, 32, cross=True), arrow(82, 112, 196, 112, "red", curve=-50), node(200, 90, "#1", 56, 32),
          GOMI(300, 0.9, "joy", "down", flip=True))
    d.say(10, 160, 220, "Отмена задания — удаление узла **из середины**. Стандартная Queue<T> так не умеет!", "r")
    e = Panel(2, 1, "#f0fdf4")
    trie = {"·": (60, 200), "с": (120, 140), "д": (120, 270), "т": (180, 110), "п": (180, 180), "е": (240, 80), "р": (240, 140),
            "к": (300, 80), "у…": (300, 140), "и…": (240, 180), "е.": (180, 270)}
    e.add(room(W2, wall="#f0fdf4"), tree(trie, [("·", "с"), ("·", "д"), ("с", "т"), ("с", "п"), ("т", "е"), ("т", "р"), ("е", "к"),
                                                 ("р", "у…"), ("п", "и…"), ("д", "е.")], 16, hl={"·", "с", "т"}),
          text(330, 85, "стек", 15, anchor="start", weight=700, color="#059669"), text(330, 145, "структура", 15, anchor="start", weight=700, color="#059669"),
          text(270, 185, "список", 15, anchor="start", weight=700, color="#64748b"), text(210, 275, "дерево", 15, anchor="start", weight=700, color="#64748b"),
          f'<rect x="440" y="70" width="180" height="34" rx="6" fill="#fff" stroke="{INK}" stroke-width="2.4"/>',
          text(452, 93, "ст|", 17, anchor="start", mono=True, weight=700), text(452, 128, "→ стек", 15, anchor="start", weight=700),
          text(452, 150, "→ структура", 15, anchor="start", weight=700),
          NOD(720, 0.85, "smug", "pointup", badge="с"))
    e.cap(14, 8, 560, "Дерево → префиксное дерево (Trie) для автодополнения. Ребро — буква, путь от корня — начало слова.")
    e.say(420, 190, 250, "Общие начала хранятся один раз. Поиск зависит от длины префикса, а не от размера словаря.", "r")
    return page("Глава 10", "Где всё это живёт", [a, b, c, d, e])


# ============================================================== ГЛАВА 11. ТРЮКИ I
def ch_list1():
    a = Panel(1, 1, "#eef2ff")
    a.add(room(400))
    labels = [("prev", "#059669"), ("cur", "#4f46e5"), ("next", "#dc2626")]
    a.add(null(20, 110), arrow(70, 104, 52, 104, "green"), node(76, 88, "10", 52, 30), node(160, 88, "20", 52, 30, hl=True),
          arrow(214, 103, 246, 103), node(250, 88, "30", 52, 30), arrow(304, 103, 330, 103), null(334, 108))
    for (t, col), x in zip(labels, (102, 186, 276)):
        a.add(text(x, 150, t, 15, weight=700, mono=True, color=col), arrow(x, 136, x, 122, "dark"))
    a.add(TI(330, 0.7, "think", "think", flip=True))
    a.cap(10, 8, 380, "1. Переворот. Три указателя: prev, cur, next.")
    a.say(10, 180, 240, "Сначала **запомни next**, потом разверни стрелку cur → prev, потом шагни.", "r")
    b = Panel(1, 1, "#ffffff")
    s1, _ = chain(20, 80, ["10", "20", "30", "20", "40", "50"], w=40, h=28, gap=14, size=12)
    s2, _ = chain(20, 160, ["50", "40", "20", "30", "20", "10"], w=40, h=28, gap=14, size=12)
    b.add(room(400, wall="#ffffff"), text(20, 70, "было", 13, anchor="start", color="#64748b"), s1, text(20, 150, "стало", 13, anchor="start", color="#64748b"), s2,
          TI(200, 0.62, "joy", "cheer"))
    b.cap(10, 8, 380, "O(N), новых узлов не создаём — только разворачиваем ссылки.")
    c = Panel(1, 1, "#fef2f2")
    c.add(room(400, wall="#fef2f2"), node(40, 90, "10", 50, 30), arrow(92, 105, 116, 105), node(120, 90, "x", 50, 30, hl=True),
          f'<path d="M 162 104 C 230 104 230 40 120 40 C 40 40 20 60 36 88" fill="none" stroke="#dc2626" stroke-width="3" marker-end="url(#ahr)"/>',
          text(230, 60, "∞", 40, color="#dc2626", weight=700), TI(200, 0.95, "dizzy", "shrug"))
    c.cap(10, 140, 200, "5. Вставка себя после x: target.Next = Head")
    c.say(250, 200, 140, "Голова кружится! Бесконечный цикл!", "l", "shout")
    d = Panel(1, 1, "#f0fdf4")
    s1, _ = chain(20, 90, ["10", "x", "30"], w=46, h=30, gap=18)
    s2, _ = chain(20, 160, ["10", "x", "30"], w=46, h=30, gap=18, ghost=())
    d.add(room(400, wall="#f0fdf4"), s1, text(268, 112, "оригинал", 13, anchor="start", color="#64748b"),
          text(120, 148, "↓ копия: новые узлы", 13, color="#059669", weight=700), s2,
          NOD(320, 0.72, "happy", "pointup", badge="copy"))
    d.say(10, 10, 300, "Сначала **копия** (новые объекты), потом вставка. Так же в функции 11 «удвоение».", "dr")
    e = Panel(1, 1, "#f8fafc")
    e.add(room(400, wall="#f8fafc"), node(20, 90, "dummy", 74, 30, ghost=True), arrow(88, 105, 110, 105),
          text(110, 80, "Head", 13, anchor="start", mono=True, weight=700, color="#4f46e5"))
    s, _ = chain(114, 90, ["20", "30", "20"], w=46, h=30, gap=18)
    e.add(s, GOMI(300, 0.85, "smug", "down", flip=True))
    e.cap(10, 8, 380, "4. Фиктивный узел перед головой.")
    e.say(10, 160, 220, "Теперь у **каждого** узла есть предыдущий — голову удаляем как всех!", "r")
    f = Panel(1, 1, "#fefce8")
    f.add(room(400, wall="#fefce8"))
    s, _ = chain(20, 70, ["10", "20", "30", "20", "40"], w=44, h=30, gap=18, hl={3})
    f.add(s, f'<path d="M 270 112 Q 180 150 40 112" fill="none" stroke="#f59e0b" stroke-width="3" stroke-dasharray="5 5" marker-end="url(#ah)"/>',
          text(160, 150, "сравниваю со всеми до него", 13, color="#b45309", weight=700), TI(200, 0.75, "worried", "hold", prop=book()))
    f.cap(10, 8, 380, "3. Сколько различных? Ответ для L: 5.")
    f.say(250, 170, 140, "Это же **O(N²)**!", "l")
    return page("Глава 11", "Трюки со списком: часть 1", [a, b, c, d, e, f])


# ============================================================== ГЛАВА 12. ТРЮКИ II
def ch_list2():
    a = Panel(1, 1, "#fef2f2")
    s1, _ = chain(14, 80, ["20", "20", "30", "20", "40"], w=44, h=30, gap=16, cross={0, 1, 3})
    s2, _ = chain(14, 150, ["30", "40"], w=44, h=30, gap=16)
    a.add(room(400, wall="#fef2f2"), s1, s2, GOMI(320, 0.75, "joy", "down", flip=True))
    a.cap(10, 8, 380, "7. Удалить все E = 20.")
    a.say(10, 210, 220, "Двадцатки в начале — отдельным **while**: у головы нет предыдущего!", "r")
    b = Panel(1, 1, "#eef2ff")
    s, _ = chain(14, 90, ["10", "20", "99", "40", "50"], w=44, h=30, gap=16, hl={2})
    b.add(room(400), text(14, 80, "cur", 13, anchor="start", mono=True, weight=700, color="#059669"), s,
          TI(90, 0.75, "think", "think"), NOD(310, 0.75, "happy", "pointup", badge="F"))
    b.cap(10, 8, 380, "8. Вставить F=99 перед первым E=40.")
    b.say(120, 150, 270, "Ищем того, у кого **Next** — нужный, и вставляем после него.", "dr")
    c = Panel(1, 1, "#fff7ed")
    s1, _ = chain(14, 90, ["10", "20", "30"], w=44, h=30, gap=18, head="L1")
    s2, _ = chain(14, 160, ["20", "40", "50"], w=44, h=30, gap=18, head="L2")
    c.add(room(400, wall="#fff7ed"), s1, s2, text(300, 120, "✂", 40, color="#dc2626"), TI(300, 0.7, "joy", "cheer"))
    c.cap(10, 8, 380, "10. Разбить по первому x = 30: одно присваивание cur.Next = null.")
    d = Panel(1, 1, "#f0fdf4")
    s, _ = chain(14, 90, ["40", "50", "50", "60", "70"], w=44, h=30, gap=14, hl={2, 3, 4}, size=13)
    d.add(room(400, wall="#f0fdf4"), paper(250, 150, 136, 60, ["lists_input.txt", "50 60 70 80"], 10, rot=3), s,
          NOD(90, 0.72, "happy", "pointup", badge="E"))
    d.cap(10, 8, 380, "9. Дописать к L список E из файла.")
    d.say(150, 220, 236, "Узлы E **копируем**, хвост L ищем один раз → O(N+M).", "l")
    e = Panel(2, 1, "#fdf4ff")
    e.add(room(W2, wall="#fdf4ff"))
    rows = [("было:", ["P", "x", "y", "B"], {1, 2}), ("после двух присваиваний:", None, None), ("стало:", ["P", "y", "x", "B"], {1, 2})]
    s, _ = chain(20, 80, ["P", "x", "y", "B"], w=46, h=30, gap=22, hl={1, 2})
    e.add(text(20, 70, "было", 14, anchor="start", color="#64748b"), s)
    e.add(text(220, 182, "промежуточно: x.Next = x — петля!", 14, anchor="start", color="#dc2626", weight=700),
          node(20, 160, "P", 46, 30), arrow(62, 175, 156, 175, curve=-24), node(88, 160, "x", 46, 30, hl=True),
          f'<path d="M 126 160 C 140 130 90 130 100 158" fill="none" stroke="#dc2626" stroke-width="3" marker-end="url(#ahr)"/>',
          node(160, 160, "y", 46, 30, hl=True))
    s, _ = chain(20, 250, ["P", "y", "x", "B"], w=46, h=30, gap=22, hl={1, 2})
    e.add(text(20, 240, "стало", 14, anchor="start", color="#64748b"), s,
          codebox(330, 60, ["prevX.Next = y;", "prevY.Next = x;   // prevY == x!", "(x.Next, y.Next) = (y.Next, x.Next);"], 12.5, w=330),
          TI(430, 0.75, "shock", "shrug"), NOD(720, 0.85, "smug", "pointup", badge="x"))
    e.cap(14, 8, 600, "12. Обмен соседних узлов — ловушка, на которой ломаются многие.")
    e.say(530, 160, 170, "Кортеж читает **оба старых значения сразу** — петля исчезает!", "dr")
    return page("Глава 12", "Трюки со списком: часть 2", [a, b, c, d, e])


# ============================================================== ГЛАВА 13. ДЕРЕВО
TREE = {"A": (200, 60), "B": (120, 120), "C": (280, 120), "D": (80, 180), "E": (240, 180), "F": (320, 180),
        "G": (120, 240), "H": (290, 240), "J": (350, 240)}
TE = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "E"), ("C", "F"), ("D", "G"), ("F", "H"), ("F", "J")]


def ch_tree():
    a = Panel(1, 1, "#fefce8")
    a.add(room(400, wall="#fefce8"), paper(20, 50, 300, 50, ["ABD*G***CE**FH**J**"], 18, rot=-2),
          NOD(320, 0.85, "happy", "pointup", badge="A"))
    a.say(14, 130, 220, "Буква — узел, звёздочка — пустое поддерево. Порядок: корень → левое → правое.", "r")
    b = Panel(1, 1, "#ffffff")
    b.add(room(400, wall="#ffffff"), tree(TREE, TE, 17), text(60, 300, "class BinaryTreeNode { char Value; Left; Right; }", 11, anchor="start", mono=True, weight=700))
    b.cap(10, 8, 150, "Получается:")
    c = Panel(1, 1, "#f5f3ff")
    frames = "".join(f'<rect x="{30 + i * 22}" y="{60 + i * 22}" width="{240 - i * 44}" height="{150 - i * 44}" rx="8" fill="none" stroke="#7c3aed" stroke-width="2.5"/>' for i in range(4))
    c.add(room(400, wall="#f5f3ff"), frames, text(150, 52, "ParseHelper(s, ref idx)", 13, mono=True, weight=700, color="#7c3aed"),
          TI(320, 0.8, "think", "think", flip=True))
    c.say(10, 230, 260, "Поддерево записано так же, как всё дерево → функция вызывает **сама себя** (рекурсия). Позиция общая — `ref int`.", "r")
    d = Panel(1, 1, "#14532d")
    d.add(board(10, 10, 380, 344, ["Прямой (К-Л-П):", "  A B D G C E F H J", "Симметричный (Л-К-П):", "  D G B A E C H F J",
                                   "Обратный (Л-П-К):", "  G D B E H J F C A", "В ширину (по уровням):", "  A B C D E F G H J"], 15, title="Обходы"))
    e = Panel(1, 1, "#ecfeff")
    e.add(room(400, wall="#ecfeff"))
    for i, q in enumerate([["A"], ["B", "C"], ["C", "D"], ["D", "E", "F"]]):
        y = 60 + i * 44
        e.add(text(14, y + 20, ["старт", "взяли A", "взяли B", "взяли C"][i], 13, anchor="start", weight=700, color="#64748b"))
        for j, v in enumerate(q):
            e.add(node(100 + j * 54, y, v, 44, 28, hl=j == 0, size=13))
    e.add(GOMI(340, 0.65, "happy", "down", flip=True))
    e.say(10, 248, 270, "В ширину — на **своей очереди**: взяли узел из начала, его детей — в конец.", "r")
    f = Panel(1, 1, "#fdf4ff")
    f.add(speedlines(400, 364, 200, 260, 30, "#f5d0fe"), floor(400, FL, "#e9d5ff"), TI(200, 1.05, "joy", "cheer"), sparkles(200, 150, 4, 46))
    f.say(20, 10, 360, "Узлов **9**, листьев **4** (G, E, H, J), высота **4**! Каждый обход — O(N)!", "d", "shout")
    return page("Глава 13", "Дерево из строки", [a, b, c, d, e, f])


# ============================================================== ЭПИЛОГ
def epilogue():
    qa = [("Как устроен узел?", "Класс: **Value** и ссылка **Next** на такой же узел. В Next — адрес, а не сам узел!"),
          ("Что хранит сам объект стека?", "Только **_head** и счётчик. Остальные узлы — по ссылкам Next."),
          ("Почему у очереди Enqueue и Dequeue за O(1)?", "Два входа: **head** и **tail**. И tail обнуляем, когда забрали последний!"),
          ("Почему 2^3^2 = 512?", "Степень **правоассоциативна**: 2^(3^2). Поэтому ^ не выталкивает ^.")]
    ps = []
    for i, (q, ans) in enumerate(qa):
        p = Panel(1, 1, ["#eef2ff", "#ecfeff", "#f0fdf4", "#fdf4ff"][i])
        p.add(room(400, wall=p.bg), TI(110 if i % 2 else 290, 0.95, ["smug", "happy", "joy", "smug"][i], ["hips", "wave", "cheer", "hips"][i], flip=i % 2 == 0))
        p.say(14, 10, 300, q, "none", extra="background:#1e293b;color:#f8fafc;border-color:#1e293b")
        p.say(150 if i % 2 else 10, 80, 240, ans, "dl" if i % 2 else "dr")
        ps.append(p)
    ps[0].cap(14, 300, 140, "10:00. Защита.")
    e = Panel(2, 1, "#fff7ed")
    e.add(speedlines(W2, 364, 400, 240, 48, "#fed7aa"), floor(W2, FL, "#fdba74"),
          f'<g transform="rotate(-8 420 110)"><rect x="350" y="70" width="150" height="70" rx="10" fill="none" stroke="#dc2626" stroke-width="6"/>'
          + text(425, 122, "ЗАЧЁТ", 36, color="#dc2626", weight=700) + "</g>",
          TI(220, 1.05, "joy", "cheer"), NOD(560, 0.95, "proud", "pointup"), GOMI(720, 0.9, "joy", "down", flip=True),
          sparkles(220, 140, 4, 50), sparkles(560, 140, 3, 40, "#a78bfa"))
    e.say(14, 10, 250, "Спасибо, сэмпай! Спасибо, Гоми-тян!", "dr", "shout")
    e.say(600, 10, 200, "Вот и вскипел наш чайник~", "dr")
    return page("Эпилог", "Защита", ps + [e])


# ============================================================== ШПАРГАЛКА
def cheatsheet():
    p = Panel(2, 3, "#fffdf5")
    W = p.W
    rules = [
        ("Узел", "class: данные (Value) + ссылка (Next, Prev, Left, Right, Children). В ссылке — адрес, null = «дальше никого»."),
        ("Структура", "= узлы + ссылки + один-два входа: стек → _head; очередь → _head и _tail; дерево → root."),
        ("Правило", "Сначала подцепи новое (`X.Next = A.Next`), потом отцепляй старое (`A.Next = X`)."),
        ("Удаление", "`A.Next = A.Next.Next` — узел без ссылок уносит сборщик мусора (GC)."),
        ("Стек", "LIFO, вершина = голова. Push / Pop / Top / isEmpty — O(1), Print — O(N)."),
        ("Очередь", "FIFO, head + tail, всё O(1). Забрали последний → `_tail = null`!"),
        ("Queue<T>", "Кольцевой массив, удвоение → O(1) амортизированно. Быстрее из-за массива."),
        ("Постфикс", "Число → Push; оператор → Pop b, Pop a, Push(a op b). T(N) = O(N)."),
        ("Станция", "Числа → выход; оператор выгоняет сильных или равных (кроме ^); «)» — до «(»."),
        ("Список", "Вставка «перед» — ищи предыдущий; копия против циклов; dummy против особого случая головы."),
        ("Дерево", "Разбор: рекурсия + ref idx. Обходы К-Л-П, Л-К-П, Л-П-К; в ширину — очередь."),
        ("Каверзы", "Пустая структура? Узел — голова? Узел — хвост? Проверяй все три случая!"),
    ]
    p.add(f'<rect x="0" y="0" width="{W}" height="{p.H}" fill="#fffdf5"/>',
          text(W / 2, 64, "Шпаргалка Нод-сэмпая", 44, color="#312e81", weight=700))
    y = 110
    for i, (h, t) in enumerate(rules):
        col = "#eef2ff" if i % 2 == 0 else "#fef9c3"
        p.add(f'<rect x="30" y="{y}" width="{W - 260}" height="66" rx="10" fill="{col}" stroke="{INK}" stroke-width="2.4"/>',
              text(46, y + 26, h, 19, anchor="start", weight=700, color="#be185d"))
        p.say(150, y + 9, W - 400, t, "none", extra="border:none;background:transparent;text-align:left;padding:0;font-size:13px")
        y += 78
    p.add(NOD(690, 1.25, "smug", "pointup", y=560, badge="42"), TI(690, 1.1, "joy", "cheer", y=830), GOMI(690, 1.05, "happy", "down", y=1090))
    return page("Бонус", "Шпаргалка", [p])


PAGES = [ch_race, ch_apps, ch_list1, ch_list2, ch_tree, epilogue, cheatsheet]
