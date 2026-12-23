#!/usr/bin/env python3
"""Движение лучей и события фильма — из самой страницы: python3 motion.py страница.html ../motion.json
heads[k][i] = [x, y, d]: где голова луча k на экране (−1…1) и как далеко она, шаг 1/30 с."""
import json, os, sys
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=False, args=["--use-gl=angle", "--use-angle=gl", "--ignore-gpu-blocklist"],
                          env={"DISPLAY": os.environ.get("DISPLAY", ":7"), "LIBGL_ALWAYS_SOFTWARE": "1"})
    pg = b.new_page(viewport={"width": 640, "height": 360})
    pg.add_init_script("window.requestAnimationFrame=()=>0")
    pg.goto("file://" + os.path.abspath(sys.argv[1]))
    pg.wait_for_timeout(500)
    data = pg.evaluate("""() => { resize(); const H = [[],[],[],[],[],[]], r = (x) => Math.round(x * 1000) / 1000;
      for (let i = 0; i < TOTAL * 30; i++) { pts.fill(0); const s = state(i / 30), B = BASIS(s), k = Math.tan(s.fov * Math.PI / 360);
        for (let j = 0; j < 6; j++) { const h = head(j), live = rayC[j * 4] > 0, d = V3.sub(h, s.c), z = V3.dot(d, B[2]);
          H[j].push(live && z > 0.02 ? [r(V3.dot(d, B[0]) / (z * k * 1.778)), r(V3.dot(d, B[1]) / (z * k)), r(z)] : null); } }
      return { heads: H, cuts: CUTS, bites: BITES, lines: lines.map((l) => [l[0], l[1], l[2]]) }; }""".replace("Hh()", "window.innerHeight"))
json.dump(data, open(sys.argv[2], "w"), ensure_ascii=False, separators=(",", ":"))
