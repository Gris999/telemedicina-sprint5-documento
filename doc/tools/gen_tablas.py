"""Genera las tablas LaTeX del documento a partir de datos_sprint5.py.

Uso: python3 tools/gen_tablas.py   (desde doc/)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import datos_sprint5 as D  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "capitulos", "gen")
os.makedirs(SALIDA, exist_ok=True)


def esc(t: str) -> str:
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
           "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\^{}"}
    return "".join(rep.get(c, c) for c in t)


def escribir(nombre, contenido):
    with open(os.path.join(SALIDA, nombre), "w", encoding="utf-8") as f:
        f.write(contenido)


def tabla_larga(cols, encabezado, filas, titulo):
    cab = " & ".join(rf"\textbf{{{h}}}" for h in encabezado) + r" \\ \hline"
    out = [rf"\begin{{longtable}}{{{cols}}}",
           rf"\caption{{{titulo}}}\\ \hline", cab, r"\endfirsthead",
           r"\hline " + cab, r"\endhead"]
    out += [" & ".join(f) + r" \\ \hline" for f in filas]
    out.append(r"\end{longtable}")
    return "\n".join(out) + "\n"


def backlog():
    filas, n = [], D.PRIMER_ID
    def add(rol, desc, prio, h, plat, crudo=False):
        nonlocal n
        filas.append([f"I-{n}", esc(rol), desc if crudo else esc(desc), prio, f"{h} h", esc(plat)])
        n += 1
    for item in D.BACKLOG:
        add(*item)
    nombres = {c[0]: c[1] for c in D.CASOS_USO}
    for cu, tareas in D.TAREAS_CU.items():
        for capa, det, h in tareas:
            add("Developers", rf"\textbf{{CU{cu}. {esc(nombres[cu])}}} --- {esc(det)} ({capa})",
                "Alta", h, D.PLATAFORMA_CAPA[capa], crudo=True)
    for item in D.CIERRE:
        add(*item)
    total = sum(int(f[4].split()[0]) for f in filas)
    filas.append(["", "", r"\textbf{Total estimado}", "", rf"\textbf{{{total} h}}", ""])
    escribir("backlog.tex", tabla_larga(
        r"|p{1.1cm}|p{1.9cm}|p{5.1cm}|p{1.5cm}|p{1cm}|p{1.7cm}|",
        ["ID", "Rol", "Característica / Funcionalidad", "Prioridad", "Tiempo", "Plataforma"],
        filas, "Product Backlog del Sprint 5"))
    return total


def requisitos():
    rf = [[f"RF-{26 + i}", esc(n), esc(d), esc(p), pr] for i, (n, d, p, pr) in enumerate(D.RF)]
    escribir("rf.tex", tabla_larga(r"|p{1.3cm}|p{3.2cm}|p{5.5cm}|p{1.8cm}|p{1.4cm}|",
             ["ID", "Funcionalidad", "Descripción", "Plataforma", "Prioridad"], rf,
             "Requisitos funcionales del Sprint 5"))
    rnf = [[f"RNF-{17 + i}", esc(n), esc(d), esc(p), pr] for i, (n, d, p, pr) in enumerate(D.RNF)]
    escribir("rnf.tex", tabla_larga(r"|p{1.4cm}|p{3.2cm}|p{5.4cm}|p{1.8cm}|p{1.4cm}|",
             ["ID", "Funcionalidad", "Descripción", "Plataforma", "Prioridad"], rnf,
             "Requisitos no funcionales del Sprint 5"))


def lista_cu():
    grupo = []
    with open(os.path.join(AQUI, "cu_grupo.txt"), encoding="utf-8") as f:
        for linea in f:
            num, nom, desc = linea.rstrip("\n").split("|", 2)
            grupo.append([f"CU{int(num):02d}", esc(nom), esc(desc), "Sprints 0--4"])
    nuevos = [[rf"\textbf{{CU{n}}}", rf"\textbf{{{esc(nom)}}}", esc(d), "Sprint 5"]
              for n, nom, *_r, d in [(c[0], c[1], c[5]) for c in D.CASOS_USO]]
    escribir("lista_cu.tex", tabla_larga(r"|p{1.1cm}|p{4cm}|p{7.1cm}|p{1.6cm}|",
             ["CU", "Nombre", "Descripción", "Sprint"], grupo + nuevos,
             "Lista de casos de uso del sistema (web y móvil)"))


def paquetes():
    filas = []
    for p, nombre in D.PAQUETES.items():
        cus = [c for c in D.CASOS_USO if c[2] == p]
        lista = r"\newline ".join(f"CU{c[0]}. {esc(c[1])}" for c in cus)
        actores = sorted({a.strip() for c in cus for a in c[3].split(",")})
        filas.append([rf"\textbf{{{p}. {nombre}}}", lista, esc(", ".join(actores))])
    escribir("paquetes.tex", tabla_larga(r"|p{3.6cm}|p{6.4cm}|p{3.9cm}|",
             ["Paquete", "Casos de uso", "Actores"], filas, "Paquetes del Sprint 5"))


if __name__ == "__main__":
    total = backlog()
    requisitos()
    lista_cu()
    paquetes()
    print(f"Tablas generadas en {os.path.normpath(SALIDA)} (backlog: {total} h)")


# ---- Capítulo 5: historias de usuario, objetivos y plan de pruebas ----
import datos_hu as H  # noqa: E402


def hu_ids():
    return [f"HU5-{H.PRIMER_HU + i}" for i in range(len(H.HU))]


def historias():
    ids = hu_ids()
    nombres = {c[0]: c[1] for c in D.CASOS_USO}
    out = []
    for hid, (cu, rol, plat, pts, h, hist, conv, crit) in zip(ids, H.HU):
        crits = "".join(rf"\item {esc(c)}" for c in crit)
        out.append(rf"""\begin{{table}}[H]
\centering\small
\begin{{tabular}}{{|p{{3.2cm}}|p{{11cm}}|}}
\hline
\multicolumn{{2}}{{|l|}}{{\cellcolor{{teal!15}}\textbf{{{hid} --- CU{cu}. {esc(nombres[cu])}}}}} \\ \hline
\textbf{{Rol / Plataforma}} & {esc(rol)} / {esc(plat)} \\ \hline
\textbf{{Estimación}} & {pts} puntos (Planning Póker) --- {h} horas \\ \hline
\textbf{{Tarjeta}} & {esc(hist)} \\ \hline
\textbf{{Conversación}} & {esc(conv)} \\ \hline
\textbf{{Confirmación}} & \vspace{{-4pt}}\begin{{itemize}}[leftmargin=*,nosep]{crits}\end{{itemize}}\vspace{{-8pt}} \\ \hline
\end{{tabular}}
\end{{table}}
""")
    escribir("historias.tex", "\n".join(out))
    # Objetivos del sprint: HU agrupadas por CU
    por_cu = {}
    for hid, hu in zip(ids, H.HU):
        por_cu.setdefault(hu[0], []).append((hid, hu[2]))
    filas = []
    for n, nom, *_ in D.CASOS_USO:
        hs = por_cu[n]
        plats = sorted({p.strip() for _, pl in hs for p in pl.split("/")})
        filas.append([r"\newline ".join(h for h, _ in hs), f"CU{n}. {esc(nom)}", " / ".join(plats)])
    escribir("objetivos.tex", tabla_larga(r"|p{2.2cm}|p{9.4cm}|p{2.6cm}|",
             ["HU", "Casos de uso", "Plataforma"], filas, "Historias de usuario del Sprint 5"))
    # Planning póker
    total_p = sum(hu[3] for hu in H.HU)
    filas = [[hid, f"CU{hu[0]}", esc(hu[1]), str(hu[3]), f"{hu[4]} h"] for hid, hu in zip(ids, H.HU)]
    filas.append(["", "", r"\textbf{Total}", rf"\textbf{{{total_p}}}", rf"\textbf{{{sum(hu[4] for hu in H.HU)} h}}"])
    escribir("poker.tex", tabla_larga(r"|p{2cm}|p{1.4cm}|p{5.4cm}|p{2.2cm}|p{2cm}|",
             ["HU", "CU", "Rol", "Puntos", "Horas"], filas, "Estimación con Planning Póker (escala Fibonacci)"))
    # Plan de pruebas a partir de criterios
    filas, k = [], 1
    for hid, hu in zip(ids, H.HU):
        for c in hu[7]:
            filas.append([f"PR-{k:02d}", hid, esc(c), "Pendiente"]); k += 1
    escribir("plan_pruebas.tex", tabla_larga(r"|p{1.4cm}|p{1.9cm}|p{9.2cm}|p{1.8cm}|",
             ["ID", "HU", "Criterio de aceptación", "Resultado"], filas, "Plan de pruebas del Sprint 5"))


if __name__ == "__main__":
    historias()
