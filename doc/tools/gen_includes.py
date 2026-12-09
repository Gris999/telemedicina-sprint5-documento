"""Inclusión de los diagramas en LaTeX con la estructura del documento grupal."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import datos_sprint5 as D
from gen_tablas import esc
G = os.path.join(os.path.dirname(__file__), "..", "capitulos", "gen")
NOM = {c[0]: c[1] for c in D.CASOS_USO}

def fig(f, cap, alto="0.8"):
    return (rf"\begin{{figure}}[H]\centering\includegraphics[width=\textwidth,height={alto}\textheight,keepaspectratio]"
            rf"{{diagramas/uml/{f}.png}}\caption{{{cap}}}\end{{figure}}" + "\n")

def titulo(n):
    return rf"\paragraph*{{CU{n}. {esc(NOM[n])}}}\mbox{{}}\par" + "\n"

open(f"{G}/uml_casos.tex", "w").write("".join(
    fig(f"uc_{p.lower()}", f"Casos de uso del paquete {p}: {esc(n)}") for p, n in D.PAQUETES.items()))
open(f"{G}/uml_navegacion.tex", "w").write("".join(
    titulo(n) + fig(f"nav_cu{n}", f"Diagrama de navegación CU{n}") for n in NOM))
open(f"{G}/uml_estado.tex", "w").write("".join(
    titulo(n) + fig(f"est_cu{n}", f"Diagrama de estado CU{n}: {esc(NOM[n])}") for n in NOM))
open(f"{G}/uml_logica.tex", "w").write("".join(
    titulo(n) + r"\textbf{Diagrama de comunicación}\par" + "\n" + fig(f"com_cu{n}", f"Diagrama de comunicación CU{n}")
    + r"\textbf{Diagrama de secuencia}\par" + "\n" + fig(f"seq_cu{n}", f"Diagrama de secuencia CU{n}") for n in NOM))
print("ok")
