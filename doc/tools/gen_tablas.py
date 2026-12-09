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
