# Colorea cabeceras de tablas (gris) y filas de título (azul claro). Idempotente.
import glob, re
for p in glob.glob('capitulos/*.tex') + glob.glob('capitulos/gen/*.tex'):
    if p.endswith('backlog_proyecto.tex'): continue
    L = open(p).read().split('\n'); dentro = 0; cambio = False
    for i, l in enumerate(L):
        if re.search(r'\\begin\{(longtable|tabular|tabularx)', l): dentro += 1
        if dentro and '\\rowcolor' not in l and '&' in l or (dentro and '\\rowcolor' not in l and l.lstrip().startswith('\\multicolumn')):
            t = l.lstrip()
            if t.startswith('\\hline'): t = t[6:].lstrip()
            pre = l[:len(l) - len(t)]
            if t.startswith('\\multicolumn') and '\\textbf' in t[:60] and t.count('&') == 0:
                L[i] = pre + '\\rowcolor{azulcl}' + t; cambio = True
            elif t.startswith('\\textbf{') and re.match(r'^(\\textbf\{[^&]*\}\s*&\s*)+\\textbf\{', t):
                L[i] = pre + '\\rowcolor{grisc}' + t; cambio = True
        if re.search(r'\\end\{(longtable|tabular|tabularx)', l): dentro = max(0, dentro - 1)
    if cambio: open(p, 'w').write('\n'.join(L))
