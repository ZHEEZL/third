# Исходники комикса

Комикс рисуется кодом: персонажи и схемы — SVG (`anime.py`, `lib.py`), сюжет — `story1.py`…`story3.py`.

```bash
python3 build.py . comic.html story1 story2 story3   # собрать HTML
node topdf.js "$PWD/comic.html" ../comic.pdf          # напечатать в PDF (нужен Playwright + Chromium)
```

Шрифты Pangolin и Caveat распространяются по лицензии SIL Open Font License (файлы `OFL-*.txt`).
