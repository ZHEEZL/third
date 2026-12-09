import sys, importlib
sys.path.insert(0, sys.argv[1])
from lib import document
pages = []
for mod in sys.argv[3:]:
    m = importlib.import_module(mod)
    pages += [f() for f in m.PAGES]
open(sys.argv[2], "w").write(document(pages, "Ти-тян и Нод-сэмпай: динамические структуры"))
