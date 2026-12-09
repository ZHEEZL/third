from story1 import *


# ============================================================== ГЛАВА 4. ПРАВИЛО ССЫЛОК
def ch_rule():
    a = Panel(2, 1, "#eef2ff")
    s, _ = chain(330, 90, ["A", "B", "C"], w=60, h=36, gap=34, size=17)
    a.add(room(W2), s, node(420, 190, "X", 60, 36, hl=True, size=17), text(450, 250, "новый узел", 15, color="#4f46e5", weight=700),
          TI(150, 1.0, "smug", "hips"))
    a.cap(14, 10, 300, "Задача: вставить новый узел X между A и B.")
    a.say(16, 70, 230, "Легкотня! Пишу `A.Next = X;` и готово!", "dr")
    b = Panel(1, 1, "#fef2f2")
    b.add(room(400, wall="#fef2f2"), node(30, 70, "A", 56, 34), arrow(80, 87, 120, 120, "blue"), node(122, 106, "X", 56, 34, hl=True),
          arrow(172, 123, 205, 123), null(207, 128),
          f'<g transform="rotate(18 300 120)">' + node(250, 60, "B", 56, 34, ghost=True) + node(320, 90, "C", 56, 34, ghost=True) + "</g>",
          text(310, 190, "у-у-упали…", 15, color="#dc2626", weight=700),
          TI(110, 0.9, "shock", "shrug"))
    b.say(200, 210, 190, "Хвост списка **пропал**?!", "l", "shout")
    c = Panel(1, 1, "#f8fafc")
    c.add(room(400, wall="#f8fafc"), bin_(110, 330, 1.0), node(70, 220, "B", 52, 30, ghost=True), node(120, 236, "C", 52, 30, ghost=True),
          GOMI(280, 1.0, "joy", "down", flip=True))
    c.say(110, 10, 280, "На B больше никто не указывал — значит, это мусор. Унесла~ ♪", "dr")
    d = Panel(1, 1, "#f0fdf4")
    d.add(room(400, wall="#f0fdf4"), text(16, 60, "Шаг 1:  X.Next = A.Next", 16, anchor="start", mono=True, weight=700, color="#059669"))
    s1, _ = chain(20, 76, ["A", "B", "C"], w=50, h=30, gap=26)
    d.add(s1, node(110, 140, "X", 50, 30, hl=True), arrow(152, 150, 172, 110, "green"),
          text(16, 222, "Шаг 2:  A.Next = X", 16, anchor="start", mono=True, weight=700, color="#4f46e5"))
    s2, _ = chain(20, 238, ["A", "X", "B", "C"], w=46, h=30, gap=20, hl={1})
    d.add(s2)
    d.cap(14, 8, 300, "Правильно — в два шага:")
    e = Panel(1, 1, "#fffbeb")
    e.add(speedlines(400, 364, 200, 250, 30, "#fde68a"), floor(400, FL, "#fcd34d"), NOD(120, 0.95, "angry", "pointup"),
          TI(310, 0.85, "worried", "hold", flip=True, prop=book()))
    e.say(10, 10, 380, "Запомни на всю жизнь: **сначала подцепи новое, потом отцепляй старое!**", "dl", "shout")
    return page("Глава 4", "Главное правило ссылок", [a, b, c, d, e])


# ============================================================== ГЛАВА 5. СТЕК
def ch_stack():
    plates = "".join(f'<ellipse cx="225" cy="{280 - i * 16}" rx="44" ry="10" fill="#fff" stroke="{INK}" stroke-width="2.5"/>' for i in range(6))
    a = Panel(1, 1, "#fdf2f8")
    a.add(room(400, wall="#fdf2f8"), f'<rect x="175" y="286" width="100" height="44" fill="#a16207"/>', plates,
          TI(80, 0.85, "think", "think"), NOD(335, 0.75, "happy", "pointup", badge="top"))
    a.say(10, 10, 200, "Стек — это как стопка тарелок?", "dl")
    a.say(190, 66, 200, "Да! **LIFO**: последней положили — первой сняли.", "dr")
    b = Panel(1, 1, "#eef2ff")
    s, _ = chain(20, 96, ["cat", "7", "56"], w=58, h=34, gap=24, head="_head", hl={0}, size=15)
    b.add(room(400), s, text(105, 152, "вершина", 15, color="#4f46e5", weight=700), text(300, 152, "дно", 15, color="#64748b", weight=700),
          NOD(320, 0.78, "happy", "pointup", badge="cat"))
    b.cap(14, 10, 370, "Вершина стека = голова списка. К ней всегда есть прямая ссылка _head.")
    b.say(14, 190, 220, "Push, Pop, Top, isEmpty трогают только голову → **O(1)**. Print обходит всех → **O(N)**.", "r")
    c = Panel(1, 1, "#ecfeff")
    c.add(room(400, wall="#ecfeff"), codebox(14, 44, ["// Push", "_head = new StackNode<T>(elem, _head);", "_count++;"], 11.5, w=372))
    s, _ = chain(30, 150, ["cat", "7", "56"], w=52, h=32, gap=22, head="_head", hl={0})
    c.add(s, TI(320, 0.7, "joy", "down"))
    c.say(20, 214, 230, "Новый узел сразу смотрит на старую голову — и сам становится головой!", "r")
    d = Panel(1, 1, "#fef2f2")
    d.add(room(400, wall="#fef2f2"), codebox(14, 44, ["// Pop", "T val = _head.Value;", "_head = _head.Next;"], 11.5, w=250),
          node(40, 160, "cat", 52, 32, ghost=True), arrow(100, 176, 150, 176, "grey", dash=True))
    s, _ = chain(150, 160, ["7", "56"], w=50, h=32, gap=20, head=None)
    d.add(s, text(120, 152, "_head", 13, mono=True, color="#4f46e5", weight=700), GOMI(330, 0.8, "joy", "down", flip=True))
    d.say(150, 220, 160, "А «cat» теперь мой~", "r")
    e = Panel(1, 1, "#fefce8")
    e.add(room(400, wall="#fefce8"), TI(80, 0.85, "think", "think"), NOD(300, 0.9, "smug", "point", flip=True))
    e.say(10, 10, 190, "А почему вершина — не хвост?", "dl", "think")
    e.say(170, 64, 220, "Чтобы снять хвост, нужен **предпоследний** узел, а ссылки назад нет: пришлось бы идти через весь список — O(N).", "dr")
    f = Panel(1, 1, "#f8fafc")
    f.add(room(400, wall="#f8fafc"), paper(14, 40, 250, 220, ["input.txt:", "3 4 1,56 1,7 1,cat 2 5 4", "",
                                                             "3  Top()   → стек пуст", "4  isEmpty → true", "1,x Push ×3 → cat 7 56",
                                                             "2  Pop()   → cat", "5  Print() → 7 56", "4  isEmpty → false"], 11, rot=-2),
          TI(330, 0.8, "joy", "wave", flip=True))
    f.say(270, 30, 120, "Пустой стек не роняет программу!", "d")
    return page("Глава 5", "Стек — стопка тарелок", [a, b, c, d, e, f])


# ============================================================== ГЛАВА 6. ПОСТФИКСНАЯ ЗАПИСЬ
def ch_rpn():
    a = Panel(1, 1, "#fdf4ff")
    a.add(room(400, wall="#fdf4ff"), text(200, 86, "7 8 + 3 2 + /", 30, weight=700, mono=True, color="#7c3aed"),
          TI(100, 0.9, "dizzy", "shrug"), NOD(300, 0.85, "happy", "pointup", badge="+"))
    a.say(10, 110, 150, "Это шифр?!", "dl", "shout")
    a.say(200, 116, 190, "Это (7+8)/(3+2). Оператор пишется **после** чисел — скобки не нужны!", "dr")
    b = Panel(2, 1, "#ffffff")
    b.add(room(W2, wall="#ffffff"))
    steps = [("7", ["7"]), ("8", ["7", "8"]), ("+", ["15"]), ("3", ["15", "3"]), ("2", ["15", "3", "2"]), ("+", ["15", "5"]), ("/", ["3"])]
    for i, (t, st) in enumerate(steps):
        x = 30 + i * 112
        b.add(text(x + 32, 92, t, 26, weight=700, mono=True, color="#4f46e5"), text(x + 32, 114, "↓", 18, color="#94a3b8"),
              cup(x + 4, 236, st, w=56, cell=26))
    b.cap(14, 8, 790, "Число → Push. Оператор → Pop b, Pop a, считаем a op b, Push результата. В конце в стеке ровно одно число.")
    b.add(TI(700, 0.65, "joy", "cheer"))
    b.say(16, 268, 420, "Глубина стека здесь — 3. Ответ — то, что осталось на дне: **3**.", "r")
    c = Panel(1, 1, "#fef2f2")
    c.add(room(400, wall="#fef2f2"), text(200, 120, "10 2 −", 30, weight=700, mono=True), text(200, 160, "= 10 − 2 = 8", 22, color="#059669", weight=700),
          text(200, 192, "≠ 2 − 10", 20, color="#dc2626", weight=700), NOD(320, 0.8, "angry", "pointup", badge="b"))
    c.say(10, 10, 300, "Осторожно: **сначала снимаем b, потом a**. Для − / ^ порядок важен!", "dr")
    d = Panel(1, 1, "#f0fdf4")
    d.add(room(400, wall="#f0fdf4"), board(14, 70, 372, 150, ["Каждый токен — один раз.", "Число: 1 Push", "Оператор: 2 Pop + 1 Push",
                                                              "≤ 3 операции O(1) на токен", "T(N) = O(N), память O(N)"], 14, title="Сложность"),
          TI(80, 0.6, "think", "think"), NOD(320, 0.6, "happy", "down", badge="N"))
    d.say(140, 10, 240, "Это тоже спросят: оцени сложность!", "dl")
    e = Panel(1, 1, "#fff7ed")
    e.add(room(400, wall="#fff7ed"), text(110, 100, "3 +", 26, weight=700, mono=True), text(110, 130, "мало операндов!", 15, color="#dc2626", weight=700),
          text(290, 100, "3 4", 26, weight=700, mono=True), text(290, 130, "лишнее число!", 15, color="#dc2626", weight=700),
          text(200, 190, "4 0 /  → деление на ноль", 15, color="#dc2626", weight=700, mono=True),
          GOMI(200, 0.62, "happy", "down"))
    e.cap(14, 10, 370, "Проверки: программа не падает, а пишет, что не так с выражением.")
    return page("Глава 6", "Постфиксная запись", [a, c, b, d, e])


# ============================================================== ГЛАВА 7. СОРТИРОВОЧНАЯ СТАНЦИЯ
def wagon(x, y, t, color="#fde68a"):
    return (f'<rect x="{x}" y="{y}" width="40" height="30" rx="5" fill="{color}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="{x + 10}" cy="{y + 33}" r="5" fill="{INK}"/><circle cx="{x + 30}" cy="{y + 33}" r="5" fill="{INK}"/>'
            + text(x + 20, y + 21, t, 16, weight=700, mono=True))


def ch_shunt():
    a = Panel(2, 1, "#ecfeff")
    a.add(room(W2, wall="#ecfeff"),
          '<line x1="10" y1="150" x2="807" y2="150" stroke="#78350f" stroke-width="5"/>',
          '<path d="M 330 150 Q 380 160 390 230 L 390 300" fill="none" stroke="#78350f" stroke-width="5"/>',
          text(390, 318, "тупик = стек операций", 15, color="#78350f", weight=700))
    for i, t in enumerate(["(", "3", "+", "2", ")"]):
        a.add(wagon(20 + i * 46, 112, t, "#bae6fd" if t.isdigit() else "#fde68a"))
    for i, t in enumerate(["7", "8", "+"]):
        a.add(wagon(560 + i * 46, 112, t, "#bae6fd" if t.isdigit() else "#bbf7d0"))
    a.add(wagon(370, 250, "/", "#fde68a"), wagon(370, 210, "(", "#fde68a"), text(70, 100, "вход →", 15, weight=700),
          text(640, 100, "→ выход", 15, weight=700), NOD(740, 0.8, "smug", "pointup", badge="^"))
    a.cap(14, 8, 560, "Алгоритм Дейкстры «сортировочная станция»: числа едут прямо в выход, операторы и скобки ждут в тупике.")
    a.say(440, 196, 230, "Перед заездом оператор выгоняет из тупика тех, кто **сильнее или равен**.", "r")
    b = Panel(1, 1, "#fefce8")
    b.add(room(400, wall="#fefce8"), board(20, 50, 220, 160, ["+  −      → 1", "*  /  :   → 2", "^         → 3"], 17, mono=True, title="Приоритеты"),
          NOD(320, 0.85, "happy", "pointup", badge="*"))
    b.say(14, 230, 230, "Кто выше по приоритету — уезжает в выход раньше.", "r")
    c = Panel(1, 1, "#f5f3ff")
    c.add(room(400, wall="#f5f3ff"), text(200, 110, ")", 70, weight=700, mono=True, color="#7c3aed"),
          motion(170, 90, 3), TI(90, 0.85, "think", "think"), NOD(310, 0.85, "happy", "down", badge=")"))
    c.say(10, 10, 180, "А закрывающая скобка?", "dl")
    c.say(180, 160, 210, "«)» выгоняет в выход всех до «(», а саму «(» выбрасывает.", "dr")
    d = Panel(1, 1, "#fdf2f8")
    d.add(room(400, wall="#fdf2f8"), text(200, 80, "2 ^ 3 ^ 2", 28, weight=700, mono=True), TI(90, 0.85, "smug", "hips"),
          NOD(310, 0.9, "smug", "pointup", badge="512"))
    d.say(10, 110, 130, "Это 64!", "dl")
    d.say(150, 96, 244, "**512!** Степень считают справа: 2^(3^2). Поэтому ^ не выгоняет ^.", "dr")
    e = Panel(1, 1, "#f0fdf4")
    e.add(room(400, wall="#f0fdf4"), text(200, 80, "-(3 - 10) : 2", 24, weight=700, mono=True),
          text(200, 116, "↓", 22, color="#94a3b8"), text(200, 150, "0 - (3 - 10) : 2", 22, weight=700, mono=True, color="#059669"),
          TI(200, 0.75, "joy", "cheer"))
    e.cap(10, 190, 230, "Унарный минус в начале и после «(» → «0 −».")
    e.say(10, 10, 150, "Хитро!", "dr")
    return page("Глава 7", "Сортировочная станция", [a, b, c, d, e])


# ============================================================== ГЛАВА 8. ОЧЕРЕДЬ
def ch_queue():
    a = Panel(1, 1, "#ecfeff")
    a.add(room(400, wall="#ecfeff"), '<rect x="16" y="190" width="60" height="140" fill="#94a3b8" stroke="#1f2937" stroke-width="3"/>',
          text(46, 180, "КАССА", 15, weight=700), chara("gomi", 120, BY, 0.7, "happy", "down", flip=True),
          chara("ti", 210, BY, 0.7, "happy", "down", flip=True), chara("nod", 300, BY, 0.7, "think", "down", flip=True, badge="3"),
          text(120, 352, "head", 14, color="#4f46e5", weight=700, mono=True), text(300, 352, "tail", 14, color="#059669", weight=700, mono=True))
    a.say(80, 10, 300, "Очередь — **FIFO**: встали в конец (tail), обслужили из начала (head).", "d")
    b = Panel(1, 1, "#eef2ff")
    s, xe = chain(14, 90, ["56", "7", "cat"], w=50, h=34, gap=18, head="head", size=15)
    b.add(room(400), s, text(xe + 2, 112, "← tail", 14, weight=700, mono=True, color="#059669"),
          codebox(14, 150, ["// Enqueue", "_tail.Next = node;", "_tail = node;"], 12, w=220),
          NOD(330, 0.78, "happy", "pointup", badge="cat"))
    b.cap(14, 10, 370, "Два входа: head — откуда забираем, tail — куда добавляем. Обе операции O(1).")
    c = Panel(1, 1, "#fef2f2")
    c.add(room(400, wall="#fef2f2"), text(20, 60, "head = NULL", 15, anchor="start", mono=True, weight=700, color="#4f46e5"),
          text(20, 90, "tail ●", 15, anchor="start", mono=True, weight=700, color="#059669"), arrow(76, 86, 120, 110, "green"),
          node(122, 96, "56", 56, 32, ghost=True), arrow(175, 112, 205, 112), node(208, 96, "new", 60, 32),
          text(240, 150, "потерялся!", 14, color="#dc2626", weight=700), TI(110, 0.85, "cry", "hold"))
    c.say(200, 190, 190, "Я забыла обнулить **tail**…", "l")
    d = Panel(1, 1, "#f0fdf4")
    d.add(room(400, wall="#f0fdf4"), codebox(14, 70, ["// Dequeue", "T val = _head.Value;", "_head = _head.Next;", "if (_head == null) _tail = null;"], 12, w=372),
          NOD(200, 0.8, "angry", "pointup", badge="!"))
    d.say(14, 10, 372, "Забрали последний элемент — **обнули и tail**, иначе новый узел прицепится к удалённому!", "none")
    e = Panel(2, 1, "#fffbeb")
    e.add(room(W2, wall="#fffbeb"), TI(150, 0.95, "think", "think"), NOD(620, 0.95, "smug", "point", flip=True))
    s, xe = chain(250, 160, ["56", "7", "cat"], w=56, h=34, gap=24, head=None)
    e.add(s, text(250, 150, "забирать отсюда?", 14, anchor="start", color="#64748b"), text(xe - 70, 222, "…или отсюда?", 14, anchor="start", color="#64748b"))
    e.say(16, 10, 250, "А почему забираем из головы, а добавляем в хвост? Нельзя наоборот?", "dl", "think")
    e.say(450, 14, 350, "Удалить **хвост** односвязного списка за O(1) нельзя: нужен предпоследний, а ссылки назад нет. Голову удалить легко, а в хвост легко добавить, если помним **_tail**.", "dr")
    return page("Глава 8", "Очередь", [a, b, c, d, e])


PAGES = [ch_rule, ch_stack, ch_rpn, ch_shunt, ch_queue]
