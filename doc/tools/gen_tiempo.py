"""Diagramas de tiempo (TikZ) con el formato del documento grupal."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import datos_sprint5 as D, datos_diag as T
from gen_tablas import esc

NOM = {c[0]: c[1] for c in D.CASOS_USO}
out = []
for cu, (u, pasos, nota) in T.TIEMPO.items():
    n = len(pasos) + 1           # pasos + "Proceso finalizado"
    t = [0]
    for _, d in pasos: t.append(t[-1] + d)
    W, H = 6.4, 1.2 * n         # ancho y alto del gráfico
    x0 = 12.6
    dx = W / n
    s = [r"\begin{figure}[H]\centering\resizebox{\textwidth}{!}{\begin{tikzpicture}[font=\small]"]
    top = H + 1.0
    s.append(rf"\draw[rounded corners=6pt, draw=black!60, fill=black!2] (0,-1.9) rectangle ({x0 + W + 0.9},{top + 0.9});")
    s.append(rf"\fill[black!8] (0,{top}) -- ({x0 + W + 0.9},{top}) -- ({x0 + W + 0.9},{top + 0.9}) -- (0,{top + 0.9}) -- cycle;")
    s.append(rf"\node[anchor=west, font=\large\bfseries] at (0.25,{top + 0.45}) {{CU{cu}: {esc(NOM[cu])}}};")
    # lista de pasos
    for i, (txt, d) in enumerate(pasos):
        y = top - 0.45 - i * (H / n)
        s.append(rf"\node[anchor=north west, text width=12cm, align=left] at (0.25,{y:.2f}) {{{i + 1}. {esc(txt)}. ({t[i]} -- {t[i + 1]} {u})}};")
    y = top - 0.45 - len(pasos) * (H / n)
    s.append(rf"\node[anchor=north west] at (0.25,{y:.2f}) {{{n}. Proceso finalizado.}};")
    s.append(rf"\node[anchor=north west, text width=12cm, align=left, font=\small\itshape] at (0.25,-0.35) {{\textbf{{Nota:}} {esc(nota)}}};")
    # rejilla, escalón y eje
    for k in range(n + 1):
        x = x0 + k * dx
        s.append(rf"\draw[dashed, black!25] ({x:.2f},0) -- ({x:.2f},{H + 0.3:.2f});")
        s.append(rf"\draw[thick] ({x:.2f},0.1) -- ({x:.2f},-0.1) node[below] {{{t[k] if k < len(t) else ''}}};")
    pts = [f"({x0:.2f},0.25)"]
    for k in range(n):
        y = 0.25 + k * (H / n)
        pts.append(f"({x0 + (k + 1) * dx:.2f},{y:.2f})")
        if k < n - 1:
            pts.append(f"({x0 + (k + 1) * dx:.2f},{y + H / n:.2f})")
    xf = x0 + n * dx
    s.append(r"\draw[very thick, red!60!black] " + " -- ".join(pts[:1] + [p for p in pts[1:]]).replace(") -- (", ") -- (") + ";")
    s.append(rf"\draw[very thick, red!60!black] ({xf:.2f},{0.25 + (n - 1) * H / n:.2f}) -- ({xf:.2f},0);")
    s.append(rf"\draw[thick, -{{Stealth[length=3mm]}}] ({x0:.2f},0) -- ({xf + 0.6:.2f},0) node[below right] {{{u}}};")
    s.append(rf"\end{{tikzpicture}}}}\caption{{Diagrama de tiempo CU{cu}: {esc(NOM[cu])}}}\end{{figure}}")
    out.append(rf"\paragraph*{{CU{cu}. {esc(NOM[cu])}}}\mbox{{}}\par" + "\n" + "\n".join(s) + "\n")
open(os.path.join(os.path.dirname(__file__), "..", "capitulos", "gen", "uml_tiempo.tex"), "w").write("\n".join(out))
print("ok")
