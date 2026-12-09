from lib import *
from anime import *

FL = 330   # уровень пола
BY = 338   # где стоят ноги


def TI(x, s=0.95, m="happy", p="down", y=BY, **k):
    return chara("ti", x, y, s, m, p, **k)


def NOD(x, s=0.95, m="happy", p="point", y=BY, badge="42", flip=False, **k):
    prop = None
    if p == "point":
        prop = pointer()
    elif p == "pointup":
        prop = pointer(hand=(40, -104), to=(70, -146))
    return chara("nod", x, y, s, m, p, prop=prop, badge=badge, flip=flip, **k)


def GOMI(x, s=0.95, m="happy", p="down", y=BY, flip=False, **k):
    return chara("gomi", x, y, s, m, p, prop=broom() if p == "down" else None, flip=flip, **k)


def room(W, bg="#eef2ff", wall="#e0e7ff"):
    return f'<rect x="0" y="0" width="{W}" height="{FL}" fill="{wall}"/>' + floor(W, FL, "#cbd5e1")


def codebox(x, y, lines, size=12.5, w=None, title=None):
    lh = size + 6
    w = w or max(len(l) for l in lines) * size * 0.62 + 24
    h = len(lines) * lh + 16 + (lh if title else 0)
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#1e1b4b" stroke="{INK}" stroke-width="3"/>']
    yy = y + 8 + size
    if title:
        s.append(text(x + 12, yy, title, size - 1, anchor="start", color="#a5b4fc", weight=700, mono=True))
        yy += lh
    for ln in lines:
        s.append(text(x + 12, yy, ln, size, anchor="start", color="#e0e7ff", mono=True))
        yy += lh
    return "".join(s)


def bignode(x, y, val="cat", w=150, h=70, label=True, nxt="•"):
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fde68a" stroke="{INK}" stroke-width="3.5"/>',
         f'<line x1="{x + w * 0.6}" y1="{y}" x2="{x + w * 0.6}" y2="{y + h}" stroke="{INK}" stroke-width="3"/>',
         text(x + w * 0.3, y + h / 2 + 9, val, 26, weight=700, mono=True)]
    if nxt == "•":
        s.append(f'<circle cx="{x + w * 0.8}" cy="{y + h / 2}" r="7" fill="{INK}"/>')
    else:
        s.append(text(x + w * 0.8, y + h / 2 + 6, nxt, 15, weight=700, mono=True))
    if label:
        s.append(text(x + w * 0.3, y - 10, "Value", 17, color="#b45309", weight=700))
        s.append(text(x + w * 0.8, y - 10, "Next", 17, color="#4f46e5", weight=700))
    return "".join(s)


def card(x, y, title, cells, w=104, h=74, color="#fff"):
    """Карточка класса узла: заголовок + ряд ячеек [(текст, цвет)]."""
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{color}" stroke="{INK}" stroke-width="2.6"/>',
         text(x + w / 2, y + 21, title, 12.5, weight=700, mono=True, color="#312e81")]
    cw = (w - 12) / len(cells)
    for i, (t, c) in enumerate(cells):
        cx = x + 6 + i * cw
        s.append(f'<rect x="{cx}" y="{y + 32}" width="{cw}" height="{h - 42}" rx="4" fill="{c}" stroke="{INK}" stroke-width="1.8"/>')
        s.append(text(cx + cw / 2, y + 32 + (h - 42) / 2 + 4, t, 9.5 if len(t) > 6 else 11, weight=700, mono=True))
    return "".join(s)


# ============================================================== ОБЛОЖКА
def cover():
    p = Panel(2, 3, "#fdf2f8")
    W, H = p.W, p.H
    p.add(speedlines(W, H, W / 2, 640, 48, "#fce7f3"))
    p.add(f'<rect x="0" y="930" width="{W}" height="200" fill="#e9d5ff"/>')
    p.add(text(W / 2, 150, "Ти-тян и Нод-сэмпай", 64, color="#312e81", weight=700))
    p.add(text(W / 2, 220, "Динамические структуры данных", 40, color="#be185d", weight=700))
    p.add(text(W / 2, 270, "манга по программе ПЗ №3: узлы, стек, очередь, списки, деревья", 22, color="#475569"))
    s, _ = chain(150, 330, ["10", "20", "30", "40", "50"], w=70, h=40, gap=40, head="head", size=18)
    p.add(s)
    p.add(chara("ti", 250, 945, 2.55, "joy", "cheer"))
    p.add(chara("nod", 560, 945, 2.55, "smug", "point", prop=pointer(), badge="42"))
    p.add(chara("gomi", 735, 960, 1.55, "happy", "down", prop=broom(), flip=True))
    p.add(sparkles(250, 470, 4, 60), sparkles(560, 470, 3, 50, "#a78bfa"))
    p.say(40, 980, 300, "Я ничего не понимаю в указателях… но завтра защита!", "ur")
    p.say(430, 990, 330, "Тогда начнём с главного: **как устроен узел** и как из узлов собирается всё остальное.", "ul")
    return page("", "", [p])


# ============================================================== ПРОЛОГ
def prologue():
    a = Panel(2, 1, "#1e1b4b")
    a.add(f'<rect x="0" y="0" width="{W2}" height="{H1}" fill="#1e1b4b"/>',
          "".join(f'<circle cx="{(i * 137) % 817}" cy="{(i * 61) % 150 + 10}" r="{1 + i % 3}" fill="#fde68a"/>' for i in range(30)),
          f'<circle cx="720" cy="70" r="34" fill="#fef9c3"/>', f'<circle cx="706" cy="60" r="34" fill="#1e1b4b"/>',
          floor(W2, FL, "#312e81"), desk(330, 640, 262), laptop(470, 262, 1.15, ("ПЗ №3", "без List<T>!", "защита 10:00")),
          TI(230, 1.0, "shock", "shrug"))
    a.cap(12, 10, 300, "Общежитие, 23:40. Завтра защита ПЗ №3 «Динамические структуры».")
    a.say(20, 76, 300, "Стек, очередь, списки, деревья… и всё на **своих узлах**, без готовых коллекций?! Я же просто чайник!", "dr", "shout")
    b = Panel(1, 1, "#fdf4ff")
    b.add(speedlines(400, 364, 250, 230, 30, "#f5d0fe"), floor(400, FL, "#e9d5ff"), NOD(250, 1.0, "smug", "point"), TI(80, 0.8, "shock", "down"),
          sparkles(250, 130, 3, 40))
    b.say(150, 10, 240, "Не паникуй, кохай! Я — **Нод-сэмпай**. Я сам — узел. Из таких, как я, собрана вся эта лаба.", "dr")
    c = Panel(1, 1, "#f1f5f9")
    c.add(room(400, wall="#f1f5f9"), GOMI(270, 1.0, "joy", "down"), TI(90, 0.85, "shock", "down"))
    c.say(140, 10, 250, "А я — **Гоми-тян**, сборщик мусора (GC). Убираю узлы, которые никому больше не нужны~", "dr")
    c.say(14, 120, 120, "Горничная?!", "dl", "shout")
    d = Panel(1, 1, "#eef2ff")
    d.add(room(400), NOD(110, 0.95, "smug", "pointup"), TI(300, 0.95, "think", "think", flip=True))
    d.say(14, 10, 230, "Первый вопрос на защите почти всегда такой: **как устроен узел?**", "dl")
    d.say(220, 110, 170, "Узел… это объект? А что внутри?", "dr", "think")
    e = Panel(1, 1, "#fff7ed")
    e.add(speedlines(400, 364, 200, 220, 30, "#fed7aa"), floor(400, FL, "#fdba74"), TI(200, 1.05, "angry", "fist"))
    e.say(40, 14, 320, "Ладно! Сэмпай, учи меня! Я выучу всё до утра!", "d", "shout")
    return page("Пролог", "Ночь перед защитой", [a, b, c, d, e])


# ============================================================== ГЛАВА 1. АНАТОМИЯ УЗЛА
def ch_node():
    a = Panel(2, 1, "#eef2ff")
    a.add(room(W2), codebox(16, 64, [
        "public class StackNode<T>",
        "{",
        "  public T Value { get; set; }",
        "  public StackNode<T>? Next { get; set; }",
        "",
        "  public StackNode(T value,",
        "                   StackNode<T>? next = null)",
        "  { Value = value; Next = next; }",
        "}"], 12.5, w=360),
        bignode(420, 120, "cat", 160, 72), arrow(565, 156, 640, 156, w=3.5), node(645, 140, "7", 64, 34),
        arrow(700, 157, 736, 157), null(738, 162),
        NOD(520, 0.78, "happy", "pointup", badge="cat"))
    a.cap(16, 10, 400, "Models/CustomStack.cs — класс узла стека. Остальные узлы в лабе устроены так же.")
    a.say(600, 10, 205, "Во мне два отсека: **Value** — данные, **Next** — ссылка на следующий узел.", "dl")
    b = Panel(1, 1, "#fdf2f8")
    nested = "".join(f'<rect x="{230 - i * 18}" y="{60 + i * 14}" width="{140 - i * 36 if 140 - i * 36 > 10 else 10}" height="{90 - i * 26 if 90 - i * 26 > 8 else 8}" rx="8" fill="#fde68a" stroke="{INK}" stroke-width="2.5" transform="translate({i * 36} {i * 13})"/>' for i in range(4))
    b.add(room(400, wall="#fdf2f8"), nested, TI(110, 1.0, "dizzy", "shrug"))
    b.say(14, 10, 200, "Стоп. В узле поле Next типа «узел». Значит, внутри узла лежит ещё узел, а в нём ещё… **матрёшка?!**", "dl")
    c = Panel(1, 1, "#ecfeff")
    c.add(room(400, wall="#ecfeff"),
          f'<rect x="150" y="120" width="120" height="50" rx="8" fill="#fde68a" stroke="{INK}" stroke-width="3"/>',
          f'<line x1="200" y1="120" x2="200" y2="170" stroke="{INK}" stroke-width="2.5"/>',
          text(175, 152, "cat", 16, weight=700, mono=True), text(235, 145, "адрес", 12, weight=700, color="#4f46e5"),
          text(235, 162, "0x7F3A", 11, mono=True, color="#4f46e5"),
          arrow(262, 145, 330, 110, "blue", 3, curve=30), node(330, 76, "7", 56, 32),
          NOD(80, 0.9, "smug", "point"))
    c.say(14, 10, 300, "Нет-нет! В **Next** лежит только **адрес** соседа (8 байт). Как номер квартиры, а не сама квартира. Поэтому узел конечного размера.", "dl")
    d = Panel(1, 1, "#f0fdf4")
    d.add(room(400, wall="#f0fdf4"),
          text(20, 92, 'new StackNode<string>("cat")', 12.5, anchor="start", mono=True, weight=700),
          node(40, 104, "cat", 64, 32), arrow(96, 120, 132, 120), null(136, 125),
          text(20, 182, 'new StackNode<string>("cat", _head)', 12.5, anchor="start", mono=True, weight=700),
          node(40, 194, "cat", 64, 32), arrow(96, 210, 132, 210), text(138, 215, "старая голова", 13, anchor="start", color="#4f46e5", weight=700),
          NOD(330, 0.82, "happy", "down"))
    d.cap(10, 10, 380, "Конструктор сразу заполняет оба поля. Параметр next по умолчанию = null. Второй вариант — это и есть Push!")
    e = Panel(1, 1, "#fefce8")
    e.add(room(400, wall="#fefce8"), TI(80, 0.85, "think", "think"), NOD(300, 0.9, "happy", "pointup"))
    e.say(10, 10, 170, "А почему **class**, а не **struct**?", "dl", "think")
    e.say(160, 74, 230, "struct копируется целиком и не может хранить поле своего же типа. Узлам нужны **общие ссылки** — значит, class.", "dr")
    return page("Глава 1", "Анатомия узла", [a, b, c, d, e])


# ============================================================== ГЛАВА 2. СЕМЬ УЗЛОВ
def ch_seven():
    Y, G, B, P = "#fde68a", "#bbf7d0", "#c7d2fe", "#fbcfe8"
    a = Panel(2, 1, "#f5f3ff")
    a.add(room(W2, wall="#f5f3ff"))
    cards = [("StackNode<T>", [("Value", Y), ("Next", B)]),
             ("QueueNode<T>", [("Value", Y), ("Next", B)]),
             ("IntListNode", [("int", Y), ("Next", B)]),
             ("PlaylistNode", [("Prev", B), ("трек", Y), ("Next", B)]),
             ("PrintJobNode", [("задание", Y), ("Next", B)]),
             ("TrieNode", [("Children", G), ("End?", Y)]),
             ("BinaryTreeNode", [("Left", B), ("char", Y), ("Right", B)])]
    for i, (t, cells) in enumerate(cards):
        a.add(card(14 + (i % 4) * 132 if i < 4 else 80 + (i - 4) * 132, 58 if i < 4 else 158, t, cells, w=124, h=86))
    a.add(NOD(680, 0.92, "smug", "pointup", badge="7"))
    a.cap(14, 8, 470, "В коде лабы семь классов узлов. Формула у всех одна:")
    a.say(590, 10, 215, "**данные + ссылки на такие же узлы**. Сколько ссылок — такая и форма!", "dl")
    b = Panel(2, 1, "#ffffff")
    s1, _ = chain(20, 70, ["a", "b", "c"], w=44, h=28, gap=18)
    b.add(room(W2, wall="#ffffff"), text(20, 52, "1 ссылка Next → цепочка", 15, anchor="start", weight=700), s1)
    b.add(text(270, 52, "Prev + Next → двусвязный", 15, anchor="start", weight=700),
          null(262, 91), arrow(300, 92, 278, 92, "grey"),
          node(305, 70, "a", 44, 28), arrow(352, 80, 366, 80), arrow(366, 92, 352, 92, "blue"),
          node(370, 70, "b", 44, 28), arrow(417, 80, 431, 80), arrow(431, 92, 417, 92, "blue"),
          node(435, 70, "c", 44, 28), arrow(482, 84, 500, 84), null(502, 89))
    b.add(text(560, 52, "Left + Right → бинарное дерево", 15, anchor="start", weight=700),
          tree({"A": (640, 86), "B": (600, 140), "C": (680, 140)}, [("A", "B"), ("A", "C")], 15))
    b.add(text(20, 160, "много ссылок Children → Trie", 15, anchor="start", weight=700),
          tree({"·": (90, 195), "с": (50, 245), "д": (130, 245), "т": (30, 295), "п": (72, 295)},
               [("·", "с"), ("·", "д"), ("с", "т"), ("с", "п")], 14))
    b.add(TI(330, 0.8, "joy", "cheer"), GOMI(470, 0.8, "happy", "down"), NOD(740, 0.8, "happy", "down", badge="A"))
    b.say(380, 160, 210, "Значит, StackNode и QueueNode — **близнецы**?", "dl")
    b.say(600, 180, 200, "По полям — да! Просто каждый файл у нас самостоятельный.", "dr")
    c = Panel(1, 1, "#f8fafc")
    c.add(room(400, wall="#f8fafc"), node(60, 150, "56", 60, 34, ghost=True), text(90, 140, "никто не держит", 13, color="#64748b"),
          bin_(170, 330, 0.9), GOMI(300, 0.95, "joy", "down", flip=True))
    c.say(14, 10, 370, "Если на узел не осталось ни одной ссылки, до него уже не добраться. Тогда я его уношу. **Удалять узлы вручную в C# не нужно~**", "dr")
    d = Panel(1, 1, "#fefce8")
    d.add(room(400, wall="#fefce8"), NOD(80, 0.85, "smug", "pointup", badge="?"), TI(300, 0.9, "joy", "wave", flip=True))
    d.say(10, 10, 220, "Блиц: что общего у всех семи классов узлов?", "dl")
    d.say(190, 70, 200, "Все — **class**, у всех данные и ссылки, а **null** значит «дальше никого»!", "dr")
    return page("Глава 2", "Семь узлов лабы", [a, b, c, d])


# ============================================================== ГЛАВА 3. КАК ИЗ УЗЛОВ СОБИРАЕТСЯ СТРУКТУРА
def ch_build():
    a = Panel(2, 1, "#eef2ff")
    obj = (f'<rect x="20" y="96" width="190" height="92" rx="10" fill="#fff" stroke="{INK}" stroke-width="3"/>'
           + text(115, 118, "объект CustomStack", 14, weight=700, color="#312e81")
           + text(36, 148, "_head ●", 16, anchor="start", mono=True, weight=700)
           + text(36, 174, "_count = 3", 16, anchor="start", mono=True, weight=700))
    s, _ = chain(250, 120, ["cat", "7", "56"], w=64, h=36, gap=30, size=16)
    a.add(room(W2), obj, arrow(112, 143, 246, 138, "blue", 3), s, NOD(690, 0.9, "smug", "pointup", badge="cat"))
    a.cap(16, 10, 520, "Главный секрет: объект структуры НЕ хранит узлы массивом. Он помнит только «входы» — head, tail, root.")
    a.say(16, 214, 420, "Объект стека знает только вершину (**_head**) и счётчик. Всех остальных находит, шагая по **Next**.", "ur")
    b = Panel(1, 1, "#f0fdf4")
    b.add(room(400, wall="#f0fdf4"), codebox(14, 50, ["var c = new IntListNode(30);", "var b = new IntListNode(20, c);",
                                                      "var a = new IntListNode(10, b);", "// Head = a"], 11.5, w=372))
    s, _ = chain(30, 170, ["10", "20", "30"], w=56, h=32, gap=26, head="Head")
    b.add(s, TI(330, 0.7, "joy", "down"))
    b.cap(14, 8, 372, "Собираем список вручную — с конца:")
    b.say(30, 230, 220, "Сначала хвост, потом тот, кто на него указывает!", "r")
    c = Panel(1, 1, "#fff7ed")
    c.add(room(400, wall="#fff7ed"))
    for i, vals in enumerate([["56"], ["7", "56"], ["cat", "7", "56"]]):
        y = 56 + i * 58
        c.add(text(14, y + 22, ["Push(56)", "Push(7)", "Push(cat)"][i], 14, anchor="start", mono=True, weight=700))
        s, _ = chain(100, y, vals, w=44, h=30, gap=16, head="_head", hl={0}, size=13)
        c.add(s)
    c.add(GOMI(340, 0.62, "happy", "down", flip=True))
    c.cap(14, 8, 300, "Стек: каждый Push кладёт новый узел перед головой.")
    d = Panel(1, 1, "#ecfeff")
    d.add(room(400, wall="#ecfeff"))
    for i, vals in enumerate([["56"], ["56", "7"], ["56", "7", "cat"]]):
        y = 56 + i * 58
        s, xe = chain(14, y, vals, w=50, h=30, gap=20, head="_head", size=13)
        d.add(s, text(xe - 4, y + 21, "← _tail", 13, anchor="start", mono=True, weight=700, color="#059669"))
    d.add(NOD(330, 0.62, "happy", "down", badge="cat"))
    d.cap(14, 8, 300, "Очередь: новый узел цепляем к хвосту, _tail переезжает.")
    e = Panel(1, 1, "#fdf4ff")
    e.add(speedlines(400, 364, 200, 250, 30, "#f5d0fe"), floor(400, FL, "#e9d5ff"), TI(110, 0.9, "joy", "cheer"),
          NOD(300, 0.85, "proud", "pointup"), sparkles(110, 160, 3, 40))
    e.say(10, 8, 250, "Поняла! **Структура = узлы + ссылки + один-два входа** (head, tail, root)!", "dl", "shout")
    e.say(220, 96, 172, "Сто баллов! А операции — это перестановка ссылок.", "dr")
    return page("Глава 3", "Как из узлов собирается структура", [a, b, c, d, e])
PAGES = [cover, prologue, ch_node, ch_seven, ch_build]
