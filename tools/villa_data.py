#!/usr/bin/env python3
"""JSON из заказа → JS-модуль страницы Villa Aureliana (страница грузит исходные модули без сборки, а JSON
модулем не импортируется во всех браузерах).

    python3 tools/villa_data.py requests/villa/finale/grid.json finale-grid
    python3 tools/villa_data.py requests/villa/cellar/box.json cellar-box
"""
import json
import os
import sys

src, name = sys.argv[1], sys.argv[2]
root = os.environ.get("VILLA_ROOT", "/home/claude/ranatar/html-generated/visual/mansion")
dst = os.path.join(root, "src", "story", name + ".js")
data = json.load(open(src, encoding="utf-8"))
with open(dst, "w", encoding="utf-8") as f:
    f.write(f"// Данные из immollimma ({src}) — не править руками: tools/villa_data.py.\n")
    f.write("export default " + json.dumps(data, ensure_ascii=False) + ";\n")
print(dst)
