# Capítulo 5: tablas de todos los sprints (datos del grupo + Sprint 5)
import re
L = open('tools/doc-grupal.txt').read().split('\n')[3901:4058]
def limpio(t):
    t = t.replace('\\*', '').replace('*', '').replace('&#10;', ' ').replace('\\\\-', '-').replace('\\\\_', '_').replace('\\\\#', '#').replace('\\#', '#').replace('\\', '')
    t = re.sub(r'\s+', ' ', t).strip()
    t = t.replace('&', '\\&').replace('%', '\\%').replace('_', '\\_').replace('#', '\\#').replace('•', '\\newline •').replace('→', '$\\rightarrow$')
    return t.lstrip('\\newline ').strip()
def celdas(l): return [limpio(c) for c in l.strip().strip('|').split('|')]
YO = 'Sandoval Sánchez Gustavo Antonio'
out = ['\\chapter{ARTEFACTOS FINAL}', '\\section{Calificación miembros de equipo SCRUM}']
# 5.1
sprint, filas, prom = None, [], {}
bloques = []
for l in L:
    if 'Sprint Review - Sprint 0' in l: break
    m = re.search(r'SPRINT \\+#(\d)', l)
    if m: sprint = m.group(1); bloques.append((sprint, [], None)); continue
    m = re.search(r'Promedio del Sprint \\+#(\d) = (\d+)', l)
    if m: bloques[-1] = (bloques[-1][0], bloques[-1][1], m.group(2)); continue
    if sprint and l.startswith('|') and 'Miembro' not in l and ':-:' not in l and l.strip('| ') :
        c = celdas(l)
        if c[0]: bloques[-1][1].append(c[:5])
bloques.append(('5', [[YO, 'Product Owner, Scrum Master y Desarrollador', '80', 'HU5-133 a HU5-170 (CU37 al CU48)', '107h']], '80'))
def tabla_sprint(s, fs, p):
    r = ['\\begin{table}[H]\\centering\\small\\begin{tabular}{|>{\\raggedright\\arraybackslash}p{3.6cm}|p{2.6cm}|p{1.2cm}|p{5cm}|p{1.4cm}|}\\hline',
         f'\\rowcolor{{azulcab}}\\multicolumn{{5}}{{|c|}}{{\\color{{white}}\\textbf{{SPRINT \\#{s}}}}} \\\\ \\hline',
         '\\rowcolor{grisc}\\textbf{Miembro} & \\textbf{Roles} & \\textbf{Notas} & \\textbf{Historias de usuarios} & \\textbf{Tiempo} \\\\ \\hline']
    for f in fs:
        hus = re.sub(r'(HU\d)\s*-\s*', r' \1-', f[3]).strip()
        r.append(f'{f[0]} & {f[1]} & {f[2]} & {hus} & {f[4]} \\\\ \\hline')
    r.append(f'\\rowcolor{{azulcl}}\\multicolumn{{5}}{{|l|}}{{\\textbf{{Promedio del Sprint \\#{s} = {p}}}}} \\\\ \\hline')
    return '\n'.join(r) + '\n\\end{tabular}\\end{table}\n'
for s, fs, p in bloques: out.append(tabla_sprint(s, fs, p))
# 5.2
out.append('\\section{Sprint Review}')
i = next(k for k, l in enumerate(L) if 'Sprint Review - Sprint 0' in l)
cur = None; rev = []
for l in L[i:]:
    if 'Sprint Retrospective' in l: break
    m = re.search(r'Sprint Review - Sprint (\d)', l)
    if m: cur = m.group(1); rev.append((cur, [])); continue
    if l.startswith('|') and 'Responsable' not in l and ':-:' not in l and l.strip('| '):
        c = celdas(l)
        if c[0]: rev[-1][1].append((c + ['', '', ''])[:3])
rev.append(('5', [(YO, 'Implementó de punta a punta (backend FastAPI, web Angular y móvil Flutter) los casos de uso CU37 al CU48: consentimientos informados, sala de espera virtual, verificación biométrica, signos vitales por cámara (rPPG), anotaciones sobre el video, movilidad articular, teleconsulta asíncrona con IA, análisis de la tos, verificación de medicamentos, predicción de inasistencias, vigilancia epidemiológica e intercambio HL7 FHIR.', 'Los doce casos de uso quedaron funcionando y desplegados, con pruebas automáticas de los algoritmos. Los modelos de IA deben validarse con datos locales.')]))
for s, fs in rev:
    out.append('{\\small\\begin{longtable}{|>{\\raggedright\\arraybackslash}p{3.2cm}|p{7.6cm}|p{4.2cm}|}\\hline')
    out.append(f'\\rowcolor{{azulcab}}\\multicolumn{{3}}{{|c|}}{{\\color{{white}}\\textbf{{Sprint Review - Sprint {s}}}}} \\\\ \\hline')
    out.append('\\rowcolor{grisc}\\textbf{Responsable} & \\textbf{Tareas Realizadas} & \\textbf{Observaciones} \\\\ \\hline')
    for f in fs: out.append(f'{f[0]} & {f[1]} & {f[2] or "Completado según lo planificado."} \\\\ \\hline')
    out.append('\\end{longtable}}\n')
def corto(t, lim=230):
    t = t.replace('\\newline ', ' ').replace('•', '').strip()
    if len(t) <= lim: return t
    cut = t[:lim]
    k = max(cut.rfind('. '), cut.rfind('.'))
    return (cut[:k + 1] if k > 80 else cut[:cut.rfind(' ')] + '...').strip()
# 5.3
out.append('\\section{Sprint Retrospective}')
i = next(k for k, l in enumerate(L) if 'Sprint Retrospective' in l and '5.3' not in l)
ret = []
for l in L[i:]:
    if '5.4' in l: break
    if l.startswith('|') and 'Miembros' not in l and ':-:' not in l and 'Sprint Retrospective' not in l and l.strip('| '):
        c = celdas(l)
        if c[0]: ret.append((c + ['', '', '', ''])[:4])
for f in ret:
    f[1:] = [corto(x, 200 if f[0].startswith('Sandoval') else 300) for x in f[1:]]
    if f[0].startswith('Sandoval'):
        f[1] += ' Sprint 5: definir primero los contratos de API evitó retrabajos y los doce casos de uso CU37 al CU48 quedaron funcionando con pruebas automáticas.'
        f[2] += ' Sprint 5: los modelos de IA se entrenaron con datos públicos y las pruebas en celular real se hicieron al final.'
        f[3] += ' Sprint 5: validar los modelos con datos locales y probar en dispositivos reales desde el inicio.'
out.append('{\\scriptsize\\begin{longtable}{|>{\\raggedright\\arraybackslash}p{2.4cm}|p{4.2cm}|p{4.2cm}|p{4.2cm}|}\\hline')
out.append('\\rowcolor{azulcab}\\multicolumn{4}{|c|}{\\color{white}\\textbf{Sprint Retrospective}} \\\\ \\hline')
out.append('\\rowcolor{grisc}\\textbf{Miembros} & \\textbf{Consideraciones Positiva} & \\textbf{Consideraciones Negativa} & \\textbf{Recomendaciones} \\\\ \\hline')
for f in ret: out.append(' & '.join(f) + ' \\\\ \\hline')
out.append('\\end{longtable}}\n')
out.append('\\section{Gráfica de Burndown y BurnUp}')
out.append('\\begin{figure}[H]\\centering\\includegraphics[width=\\textwidth]{img/graf/burnup_total.png}\\caption{Burnup del proyecto completo (Sprints 0 al 5)}\\end{figure}')
out.append('\\begin{figure}[H]\\centering\\includegraphics[width=\\textwidth]{img/graf/burndown_total.png}\\caption{Burndown del proyecto completo (Sprints 0 al 5)}\\end{figure}')
open('capitulos/06-artefactos.tex', 'w').write('\n'.join(out) + '\n')
print([(s, len(f)) for s, f, p in bloques], [(s, len(f)) for s, f in rev], len(ret))
