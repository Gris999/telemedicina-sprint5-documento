"""Tablas del Sprint 5 con el formato del documento grupal:
Gantt en tabla (ID, CÓDIGO, TAREA, días), tarjetas de historia por CU y Sprint Backlog."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import datos_sprint5 as D, datos_hu as H
from gen_tablas import esc, escribir

RESP = "Sandoval Sánchez Gustavo Antonio"
DIAS = ["03", "04", "05", "06", "07", "08", "09"]
DIAS_PAQ = {"P1": ["06"], "P2": ["06", "07"], "P3": ["07", "08"], "P4": ["08"]}
DIAS_BACKLOG = [["03"], ["03"], ["03"], ["04"], ["05"], ["05"]]
NOMBRE = {c[0]: c[1] for c in D.CASOS_USO}
PAQ = {c[0]: c[2] for c in D.CASOS_USO}


def tareas():
    """(id, texto, horas, días) en el orden del Product Backlog."""
    out, n = [], D.PRIMER_ID
    for (rol, desc, prio, h, plat), dias in zip(D.BACKLOG, DIAS_BACKLOG):
        out.append((n, desc, h, dias)); n += 1
    for cu, ts in D.TAREAS_CU.items():
        for capa, det, h in ts:
            out.append((n, f"CU{cu}. {NOMBRE[cu]} — {det} ({capa})", h, DIAS_PAQ[PAQ[cu]])); n += 1
    for rol, desc, prio, h, plat in D.CIERRE:
        out.append((n, desc, h, ["09"])); n += 1
    return out


def gantt():
    filas = []
    for k, (i, txt, h, dias) in enumerate(tareas(), 1):
        celdas = " & ".join(r"\cellcolor{teal!60}" if d in dias else "" for d in DIAS)
        filas.append(f"{k} & SP5-{k} & {esc(txt)} & {celdas} \\\\ \\hline")
    cab = (r"\multicolumn{10}{|l|}{\cellcolor{teal!15}\textbf{SPRINT 5}} \\ \hline" "\n"
           r"\textbf{ID} & \textbf{CÓDIGO} & \textbf{TAREA} & \multicolumn{7}{c|}{\textbf{DICIEMBRE}} \\ \cline{4-10}" "\n"
           r" & & & " + " & ".join(rf"\textbf{{{d}}}" for d in DIAS) + r" \\ \hline")
    escribir("gantt.tex", "{\\scriptsize\n\\begin{longtable}{|p{0.5cm}|p{1.1cm}|p{7.6cm}|" + "p{0.35cm}|" * 7 + "}\n"
             + r"\caption{Diagrama de Gantt del Sprint 5}\\ \hline" + "\n" + cab + "\n\\endfirsthead\n\\hline\n" + cab
             + "\n\\endhead\n" + "\n".join(filas) + "\n\\end{longtable}}\n")


def capturas(n):
    import glob, os
    fs = sorted(f for f in glob.glob("img/s5/*.jpg") if any(str(n) in t for t in os.path.basename(f)[:-4].split("_")[1:] if t.startswith("cu") for _ in [0]) or f"cu{n}" in f or (f"_{n}" in f))
    fs = [f for f in sorted(glob.glob("img/s5/*.jpg")) if str(n) in os.path.basename(f).replace("cu", " ").split("_")[-1] or f"cu{n}" in os.path.basename(f)]
    if not fs:
        return ""
    web = [f for f in fs if "web_" in f]; mov = [f for f in fs if "mov_" in f]
    partes = []
    for f in web:
        partes.append(rf"\begin{{figure}}[H]\centering\includegraphics[width=0.85\textwidth,height=0.32\textheight,keepaspectratio]{{{f}}}\caption{{Captura web --- CU{n}}}\end{{figure}}")
    if mov:
        ims = r"\hfill".join(rf"\includegraphics[height=0.3\textheight,keepaspectratio]{{{f}}}" for f in mov)
        partes.append(rf"\begin{{figure}}[H]\centering {ims}\caption{{Captura móvil --- CU{n}}}\end{{figure}}")
    return "\n".join(partes) + "\n"


def historias():
    """Una tarjeta por caso de uso, como en el documento grupal."""
    out = []
    for n, nom, paq, act, plat, desc in D.CASOS_USO:
        hus = [hu for hu in H.HU if hu[0] == n]
        horas = sum(t[2] for t in D.TAREAS_CU[n])
        como = " ".join(esc(hu[5]) for hu in hus)
        crits = "".join(rf"\item {esc(c)}" for hu in hus for c in hu[7])
        prio = "Alta" if paq in ("P1", "P4") else "Media/Alta"
        out.append(rf"""\begin{{table}}[H]\centering\small
\begin{{tabular}}{{|p{{4cm}}|p{{10.2cm}}|}}\hline
\multicolumn{{2}}{{|l|}}{{\textbf{{{esc(nom)}}}}} \\ \hline
\textbf{{Código:}} CU{n} & {como} \\ \hline
\textbf{{Prioridad:}} {prio} & \textbf{{Estimación:}} {horas} horas \\ \hline
\multicolumn{{2}}{{|p{{14.6cm}}|}}{{\textbf{{Criterios de Aceptación:}}\vspace{{-4pt}}\begin{{itemize}}[leftmargin=*,nosep]{crits}\end{{itemize}}}} \\ \hline
\multicolumn{{2}}{{|l|}}{{\textbf{{Responsable:}} {RESP}}} \\ \hline
\end{{tabular}}\end{{table}}
{capturas(n)}""")
    escribir("historias.tex", "\n".join(out))


def sprint_backlog():
    filas = [rf"\textbf{{I-{i}}} & {esc(t)} & {RESP} & Terminado & {h} horas \\ \hline" for i, t, h, _ in tareas()]
    total = sum(t[2] for t in tareas())
    cab = r"\textbf{ID} & \textbf{Tarea} & \textbf{Responsable} & \textbf{Estado} & \textbf{Tiempo} \\ \hline"
    escribir("sprint_backlog.tex", "{\\small\n\\begin{longtable}{|p{1.1cm}|p{7.4cm}|p{2.6cm}|p{1.6cm}|p{1.4cm}|}\n"
             + r"\caption{Sprint Backlog del Sprint 5}\\ \hline" + "\n"
             + r"\multicolumn{5}{|l|}{\textbf{Sprint 5}} \\ \hline" + "\n"
             + r"\multicolumn{5}{|l|}{\textbf{Objetivo: Desarrollar todos los CU: 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48}} \\ \hline" + "\n"
             + r"\multicolumn{2}{|l|}{\textbf{Fecha Inicio: 03/12/2026}} & \multicolumn{3}{l|}{\textbf{Fecha Fin: 09/12/2026}} \\ \hline" + "\n"
             + cab + "\n\\endfirsthead\n\\hline\n" + cab + "\n\\endhead\n" + "\n".join(filas)
             + "\n" + rf" & \textbf{{Total}} & & & \textbf{{{total} horas}} \\ \hline" + "\n\\end{longtable}}\n")


if __name__ == "__main__":
    gantt(); historias(); sprint_backlog()
    print("ok", len(tareas()), sum(t[2] for t in tareas()))
