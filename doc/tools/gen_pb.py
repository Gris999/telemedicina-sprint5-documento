# Product Backlog de todo el proyecto: Sprints 0-4 del grupo + Sprint 5
import re
L = open('tools/doc-grupal.txt').read().split('\n')[1438:1700]
def lim(s): return re.sub(r'\\\*|\*', '', s).replace('\\#', '#').strip().replace('&', '\\&').replace('%', '\\%').replace('_', '\\_')
filas, sprint = [], None
for l in L:
    if not l.startswith('|'):
        if filas and l.startswith('#'): break
        continue
    c = [lim(x) for x in l.strip().strip('|').split('|')]
    if c[0].startswith('SPRINT'): filas.append(('S', c[0])); continue
    if c[0] in ('Scrum Master', 'Product Owner'): filas.append(('R', c[0], c[1])); continue
    if c[0].startswith('I-') and len(c) >= 6: filas.append(('I', c[:6]))
out = [r"\begin{longtable}{|p{1.1cm}|p{2cm}|p{5.2cm}|p{1.5cm}|p{1.3cm}|p{1.8cm}|}",
       r"\caption{Product Backlog del proyecto}\\ \hline",
       r"\rowcolor{azulcab}\multicolumn{6}{|c|}{\textbf{\color{white}Product Backlog}} \\ \hline",
       r"\rowcolor{grisc}\textbf{Proyecto} & \multicolumn{5}{p{12.4cm}|}{Plataforma Web y Móvil de Telemedicina General y Especializada con Gestión Dinámica de Fichas Médicas, Integración Digital de Laboratorios y Asistencia Inteligente de Tratamiento} \\ \hline",
       r"\endfirsthead",
       r"\hline\rowcolor{grisc}\textbf{ID} & \textbf{Rol} & \textbf{Características / Funcionalidad} & \textbf{Prioridad} & \textbf{Tiempo} & \textbf{Plataforma} \\ \hline",
       r"\endhead"]
cab = r"\rowcolor{grisc}\textbf{ID} & \textbf{Rol} & \textbf{Características / Funcionalidad} & \textbf{Prioridad} & \textbf{Tiempo estimado} & \textbf{Plataforma} \\ \hline"
def bloque(nombre, sm, po):
    out.append(r"\rowcolor{azulcab}\multicolumn{6}{|c|}{\textbf{\color{white}%s}} \\ \hline" % nombre)
    out.append(r"\rowcolor{azulcl}\textbf{Scrum Master} & \multicolumn{5}{l|}{%s} \\ \hline" % sm)
    out.append(r"\rowcolor{azulcl}\textbf{Product Owner} & \multicolumn{5}{l|}{%s} \\ \hline" % po)
    out.append(cab)
roles = {}
i = 0
while i < len(filas):
    f = filas[i]
    if f[0] == 'S':
        sm = filas[i+1][2]; po = filas[i+2][2]
        bloque(f[1].title().replace('Sprint', 'Sprint'), sm, po); i += 3; continue
    if f[0] == 'I':
        out.append(' & '.join(f[1]) + r" \\ \hline")
    i += 1
bloque("Sprint 5", "Sandoval Sánchez Gustavo Antonio", "Sandoval Sánchez Gustavo Antonio")
mio = open('capitulos/gen/backlog.tex').read().split('\\endhead')[1].replace('\\end{longtable}', '').strip()
out.append(mio)
out.append(r"\end{longtable}")
open('capitulos/gen/backlog_proyecto.tex', 'w').write('\n'.join(out) + '\n')
print(sum(1 for f in filas if f[0] == 'I'), 'filas del grupo')
