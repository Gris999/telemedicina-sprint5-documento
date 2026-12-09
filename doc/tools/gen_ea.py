"""Genera el script JScript que construye el modelo UML 2.5 del Sprint 5 en
Enterprise Architect (COM) y exporta cada diagrama a PNG.

Todas las líneas son ortogonales: las rectas salen de objetos alineados y las
demás llevan sus puntos de quiebre (Path) calculados aquí, para que ninguna
línea se superponga con otra ni con un nodo.

Uso (desde doc/):  python3 tools/gen_ea.py && tools/ea_run.sh
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import datos_sprint5 as D  # noqa: E402
import datos_uml as U  # noqa: E402
import datos_ea as X  # noqa: E402
import datos_diag as N  # noqa: E402

BOTTLE = os.path.expanduser("~/Library/Application Support/CrossOver/Bottles/ea-sig/drive_c/telemed")
NOMBRE_CU = {c[0]: c[1] for c in D.CASOS_USO}
ACTORES_CU = {c[0]: [a.strip() for a in c[3].split(",")] for c in D.CASOS_USO}
PAQ_CU = {c[0]: c[2] for c in D.CASOS_USO}
SOLO = set(sys.argv[1:])  # secciones a generar (vacío = todas)

L = []
w = L.append
_n = [0]


def js(s):
    return json.dumps(s, ensure_ascii=True)


def var():
    _n[0] += 1
    return f"v{_n[0]}"


class Diag:
    """Diagrama con posiciones conocidas para calcular rutas."""

    def __init__(self, pkg, nombre, tipo, archivo):
        self.v = var()
        self.archivo = archivo
        self.pos = {}
        w(f'var {self.v} = diagrama({pkg}, {js(nombre)}, "{tipo}");')

    def poner(self, ev, x, y, ancho, alto, clave=None):
        w(f'poner({self.v}, {ev}, {int(x)}, {int(y)}, {int(ancho)}, {int(alto)});')
        self.pos[ev if clave is None else clave] = (x, y, ancho, alto)

    def cx(self, k):
        x, y, a, h = self.pos[k]
        return x + a / 2

    def cy(self, k):
        x, y, a, h = self.pos[k]
        return y + h / 2

    def exportar(self):
        w(f'exportar({self.v}, "{self.archivo}");')


def conectar(a, b, tipo, nombre="", estereo="", ruta=None, etiqueta=None):
    """ruta: puntos de quiebre (x, y) en coordenadas del diagrama (y hacia abajo).
    etiqueta: desplazamiento (ox, oy) de la etiqueta central."""
    c = var()
    w(f'var {c} = conectar({a}, {b}, "{tipo}", {js(nombre)}, {js(estereo)});')
    if ruta:
        p = "".join(f"{int(x)}:{-int(y)};" for x, y in ruta)
        w(f'RUTA[{c}.ConnectorID] = "{p}";')
    if etiqueta:
        ox, oy = etiqueta
        ancho = max(len(t) for t in nombre.split("\n")) * 6 + 10
        alto = 13 * (nombre.count("\n") + 1)
        w(f'GEO[{c}.ConnectorID] = "SX=0;SY=0;EX=0;EY=0;$LLB=;LLT=;LMT=CX={ancho}:CY={alto}:OX={int(ox)}:OY={int(oy)}:'
          f'HDN=0:BLD=0:ITA=0:UND=0:CLR=-1:ALN=0:DIR=0:ROT=0;LMB=;LRT=;LRB=;IRHS=;ILHS=;";')
    return c


def derecha_de(nombre):
    """Desplazamiento que deja la etiqueta a la derecha de una línea vertical."""
    ancho = max(len(t) for t in nombre.split("\n")) * 6 + 10
    return (ancho // 2 + 8, 0)


CAB = r"""// Generado por tools/gen_ea.py - no editar a mano
var r = new ActiveXObject("EA.Repository");
if (!r.OpenFile("C:\\telemed\\sprint5.qea")) { WScript.Echo("No se pudo abrir"); WScript.Quit(1); }
var proj = r.GetProjectInterface();
var modelo = r.Models.GetAt(0);
for (var i = modelo.Packages.Count - 1; i >= 0; i--) { modelo.Packages.DeleteAt(i, true); }
modelo.Packages.Refresh();
var exportados = []; var RUTA = {}; var GEO = {};
var LOG = new ActiveXObject("Scripting.FileSystemObject").CreateTextFile("C:\\telemed\\log.txt", true);
function paquete(padre, nombre) { var p = padre.Packages.AddNew(nombre, ""); p.Update(); padre.Packages.Refresh(); return p; }
function diagrama(p, nombre, tipo) { var d = p.Diagrams.AddNew(nombre, tipo); d.ShowPackageContents = false; d.HighlightImports = false; d.Update(); return d; }
function elemento(p, nombre, tipo, estereo) {
  var e = p.Elements.AddNew(nombre, tipo); if (estereo) e.Stereotype = estereo; e.Update(); return e; }
function hijo(pad, nombre, tipo, estereo) { var e = pad.Elements.AddNew(nombre, tipo); if (estereo) e.Stereotype = estereo; e.Update(); return e; }
function poner(d, e, l, t, w, h) {
  var o = d.DiagramObjects.AddNew("l=" + l + ";r=" + (l + w) + ";t=" + t + ";b=" + (t + h) + ";", "");
  o.ElementID = e.ElementID; o.Update(); return o; }
function conectar(a, b, tipo, nombre, estereo) {
  var c = a.Connectors.AddNew(nombre || "", tipo); c.SupplierID = b.ElementID;
  if (estereo) c.Stereotype = estereo; c.Update(); return c; }
function multiplicidad(c, a, b) { var cc = r.GetConnectorByID(c.ConnectorID);
  cc.ClientEnd.Cardinality = a; cc.SupplierEnd.Cardinality = b; cc.ClientEnd.Update(); cc.SupplierEnd.Update(); cc.Update(); }
function atributos(e, lista) {
  for (var i = 0; i < lista.length; i++) { var par = lista[i].split(": ");
    var a = e.Attributes.AddNew(par[0], par[1] || ""); a.Visibility = "Private"; a.Update(); } e.Attributes.Refresh(); }
function operaciones(e, lista) {
  for (var i = 0; i < lista.length; i++) { var nom = lista[i].split("(")[0];
    var arg = lista[i].substring(lista[i].indexOf("(") + 1, lista[i].indexOf(")"));
    var o = e.Methods.AddNew(nom, "void"); o.Update();
    if (arg) { var pa = o.Parameters.AddNew(arg, "str"); pa.Update(); o.Parameters.Refresh(); }
    o.Update(); } e.Methods.Refresh(); }
function exportar(d, archivo) { LOG.WriteLine("exp " + archivo);
  d.DiagramObjects.Refresh(); d.Update(); d.DiagramLinks.Refresh();
  for (var i = 0; i < d.DiagramLinks.Count; i++) { var lk = d.DiagramLinks.GetAt(i); var cambia = false;
    if (RUTA[lk.ConnectorID]) { lk.Style = "Mode=3;TREE=OS;"; lk.Path = RUTA[lk.ConnectorID]; cambia = true; }
    if (GEO[lk.ConnectorID]) { lk.Geometry = GEO[lk.ConnectorID]; cambia = true; }
    if (!RUTA[lk.ConnectorID] && d.Type != "Sequence") { lk.Style = "Mode=3;TREE=OS;"; cambia = true; }
    if (cambia) lk.Update(); }
  r.ReloadDiagram(d.DiagramID);
  var ok = proj.PutDiagramImageToFile(d.DiagramGUID, "C:\\telemed\\img\\" + archivo + ".png", 1);
  exportados.push(archivo + "=" + ok); }
var raiz = paquete(modelo, "Sprint 5 - Teleconsulta segura, accesible e inteligente");
"""


# ====================================================================== casos de uso
def casos_de_uso():
    w('var pCU = paquete(raiz, "Casos de uso"); var act = {}; var cu = {}; var ex = {};')
    for a in ["Paciente", "Médico", "Administrador", "Recepción"]:
        w(f'act[{js(a)}] = elemento(pCU, {js(a)}, "Actor");')
    for n, nom in NOMBRE_CU.items():
        w(f'cu[{n}] = elemento(pCU, {js(f"CU{n} {nom}")}, "UseCase");')
    for n, nom in X.EXISTENTES.items():
        w(f'ex[{n}] = elemento(pCU, {js(nom)}, "UseCase", "existente");')
    for p, nombre in D.PAQUETES.items():
        cus = [n for n in NOMBRE_CU if PAQ_CU[n] == p]
        acts = [a for a in ["Paciente", "Médico", "Administrador", "Recepción"] if any(a in ACTORES_CU[n] for n in cus)]
        cuenta = {a: sum(a in ACTORES_CU[n] for n in cus) for a in acts}
        izq = max(acts, key=lambda a: (cuenta[a], a == "Paciente"))
        der = [a for a in acts if a != izq]
        rels = [(a_, b_, e) for a_, b_, e in X.RELACIONES if a_ in cus or b_ in cus]
        d = Diag("pCU", f"{p}. {nombre}", "Use Case", f"uc_{p.lower()}")
        FILA, UCX, UCW, UCH = 190, 300, 210, 80
        mid = {n: 110 + FILA * i for i, n in enumerate(cus)}
        exs, ocup = {}, set()
        for a_, b_, _ in rels:
            for e_, o_ in ((a_, b_), (b_, a_)):
                if e_ in X.EXISTENTES and e_ not in exs:
                    f = cus.index(o_)
                    k = sum(1 for v in exs.values() if v[0] == f)
                    exs[e_] = (f, k)
        EXX, EXW, EXH = 600, 200, 60
        ncol = 1 + max([k for _, k in exs.values()] + [0])
        DX = 230 * (ncol - 1)
        alto = max([mid[n] + 70 for n in cus] + [110 + FILA * f + 45 + EXH + 30 for f, _ in exs.values()])
        w(f'var lim = elemento(pCU, {js("Plataforma de Telemedicina - " + p)}, "Boundary");')
        d.poner("lim", 240, 30, 600 + DX, alto)
        for n in cus:
            d.poner(f"cu[{n}]", UCX, mid[n] - UCH // 2, UCW, UCH)
        for e_, (f, k) in exs.items():
            d.poner(f"ex[{e_}]", EXX + 230 * k, 110 + FILA * f + 45, EXW, EXH)
        mis = [n for n in cus if izq in ACTORES_CU[n]]
        ay = mid[mis[len(mis) // 2]]
        d.poner(f"act[{js(izq)}]", 80, ay - 45, 50, 90)
        for n in mis:
            if mid[n] == ay:
                conectar(f"act[{js(izq)}]", f"cu[{n}]", "UseCase")
            else:
                s = -1 if mid[n] < ay else 1
                orden = sorted([m for m in mis if (mid[m] - ay) * s > 0], key=lambda m: -abs(mid[m] - ay))
                j = orden.index(n)
                conectar(f"act[{js(izq)}]", f"cu[{n}]", "UseCase",
                         ruta=[(160 + 25 * j, ay + s * (35 - 12 * j)), (160 + 25 * j, mid[n])])
        filas_libres = list(range(len(cus)))
        entradas = {n: [-32, 2] for n in cus}
        carril = 770 + DX
        for a in der:
            suyos = [n for n in cus if a in ACTORES_CU[n]]
            f = cus.index(suyos[0])
            if f not in filas_libres:
                f = min(filas_libres, key=lambda z: abs(z - f))
            filas_libres.remove(f)
            fy = mid[cus[f]] - 15
            d.poner(f"act[{js(a)}]", 900 + DX, fy - 45, 50, 90)
            otros = 0
            for n in suyos:
                if n == cus[f]:
                    conectar(f"act[{js(a)}]", f"cu[{n}]", "UseCase")
                else:
                    ey = mid[n] + entradas[n].pop(0)
                    s = -1 if ey < fy else 1
                    conectar(f"act[{js(a)}]", f"cu[{n}]", "UseCase",
                             ruta=[(carril, fy + s * (15 + 12 * otros)), (carril, ey)])
                    carril += 25
                    otros += 1
        salidas = {n: [20, 36] for n in cus}
        for a_, b_, est in rels:
            nuevo, exist = (a_, b_) if a_ in cus else (b_, a_)
            if exist not in X.EXISTENTES:
                continue
            sy = mid[nuevo] + salidas[nuevo].pop(0)
            fe, ke = exs[exist]
            xcol = EXX + 230 * ke + EXW / 2 + (-50 if fe == cus.index(nuevo) else 50)
            if a_ == nuevo:
                conectar(f"cu[{a_}]", f"ex[{b_}]", "Dependency", "", est, ruta=[(xcol, sy)])
            else:
                conectar(f"ex[{a_}]", f"cu[{b_}]", "Dependency", "", est, ruta=[(xcol, sy)])
        d.exportar()



# ====================================================================== paquetes y casos de uso (3.9)
PAQ_GRUPO = [
    ("auth", "Autenticacion y Seguridad", [
        "CU01. Inicio de sesion de Usuario", "CU02. Gestionar usuarios del sistema", "CU26. Administrar roles y permisos",
        "CU21. Consultar y Exportar Bitácora de Auditoría Clínica", "CU23. Recuperar Acceso", "CU24. Cierre de sesion de Usuario",
        39]),
    ("medical_records", "Registros Medicos", [
        "CU03. Gestionar Perfil y Expediente de Pacientes", "CU09. Gestionar Fichas", "CU10. Emitir Solicitudes de Exámenes de Laboratorio",
        "CU11. Cargar, Sincronizar e Integrar Resultados de Laboratorio", "CU12. Consultar Documentos Clínicos y Exámenes",
        "CU16. Emitir y Validar Recetas Médicas Digitales", "CU17. Gestionar y Monitorear Tratamientos Médicos",
        "CU28. Gestionar Historia Clínica Electrónica (HCE) Dinámica", 37, 42, 44, 45, 48]),
    ("appointments", "Citas y Agenda", [
        "CU04. Gestionar Perfil Profesional de Médicos y Especialistas", "CU05. Gestionar Agenda Médica",
        "CU06. Buscar Especialistas y Disponibilidad", "CU07. Inscribirse y Reasignar Turnos en Lista de Espera",
        "CU08. Consultar y Actualizar Tiempos de Espera (Live Queue)", "CU25. Gestionar consulta médica",
        "CU29. Registrar y vincular médico a la entidad", 38, 46]),
    ("communications", "Comunicaciones", [
        "CU14. Ejecutar Teleconsulta Médica Remota (WebRTC)", "CU15. Interactuar por Chat y Mensajería Segura",
        "CU20. Recibir Notificaciones y Recordatorios Multicanal", 40, 41]),
    ("ai_assistant", "Asistente Inteligente", [
        "CU13. Realizar Triaje Preliminar Asistido por Inteligencia Artificial",
        "CU18. Recibir Asistencia Inteligente de Tratamiento", 43]),
    ("analytics", "Reportes y Analitica", [
        "CU22. Generar Reportes Clínicos y Administrativos", "CU27. Exportar documentos medicos y administrativos", 47]),
]


def paquetes_cu():
    w('var pPK = paquete(raiz, "Paquetes y casos de uso"); var pk = {}; var uk = {};')
    for clave, titulo, lista in PAQ_GRUPO:
        nombres = [x if isinstance(x, str) else f"CU{x}. {NOMBRE_CU[x]}" for x in lista]
        n = len(nombres)
        S, Y0, UX, UW, UH = 92, 60, 680, 220, 80
        ys = [Y0 + 40 + S * i for i in range(n)]
        c = (ys[0] + ys[-1]) / 2
        FW, FH = 300, max(170, 14 * n + 40)
        ftop, fx = c - FH / 2 + 15, 40
        d = Diag("pPK", f"{titulo} ({clave})", "Package", f"pkg_{clave}")
        w(f'pk[{js(clave)}] = paquete(pPK, {js(f"{titulo.lower()} ({clave})")});')
        d.poner(f'pk[{js(clave)}].Element', fx, ftop - 15, FW, FH, clave)
        borde_y0, borde_y1 = ftop + 15, ftop - 15 + FH - 15
        for i, nom in enumerate(nombres):
            w(f'uk[{js(nom)}] = elemento(pPK, {js(nom)}, "UseCase");')
            d.poner(f'uk[{js(nom)}]', UX, ys[i] - UH / 2, UW, UH, nom)
            e = borde_y0 + (borde_y1 - borde_y0) * (i / max(n - 1, 1))
            arriba = ys[i] < c
            k = i if arriba else n - 1 - i
            lane = 400 + 18 * k
            if abs(ys[i] - e) < 2:
                ruta, et = None, (110, -10)
            else:
                ruta, et = [(lane, ys[i]), (lane, e)], ((UX - lane) / 2, (ys[i] - e) / 2 - 10)
            cn = conectar(f'uk[{js(nom)}]', f'pk[{js(clave)}].Element', "Realisation", "", "trace", ruta=ruta)
            w(f'GEO[{cn}.ConnectorID] = "SX=0;SY=0;EX=0;EY=0;$LLB=;LLT=;LMT=CX=50:CY=13:OX={int(et[0])}:OY={int(et[1])}:'
              f'HDN=0:BLD=0:ITA=0:UND=0:CLR=-1:ALN=0:DIR=0:ROT=0;LMB=;LRT=;LRB=;IRHS=;ILHS=;";')
        d.exportar()


# ====================================================================== secuencia y comunicación
def secuencias():
    w('var pSeq = paquete(raiz, "Lógica de negocio");')
    SUB = {"alt": 0, "opt": 1, "loop": 4}
    for n, (parts, msgs) in U.SECUENCIAS.items():
        w(f'var ps = paquete(pSeq, {js(f"CU{n}")});')
        d = Diag("ps", f"CU{n}. {NOMBRE_CU[n]}", "Sequence", f"seq_cu{n}")
        w("var ll = [];")
        for i, (nom, tipo) in enumerate(parts):
            if tipo == "Actor":
                w(f'll[{i}] = elemento(ps, {js(nom)}, "Actor");')
            else:
                w(f'll[{i}] = elemento(ps, {js(":" + nom)}, "Sequence");')
            d.poner(f"ll[{i}]", 30 + i * 170, 30, 120, 60)
        for k, (a, b, txt, ret) in enumerate(msgs):
            w(f'var c = conectar(ll[{a}], ll[{b}], "Sequence", {js(f"{k + 1}: {txt}")}); c.SequenceNo = {k + 1}; '
              f'c.DiagramID = {d.v}.DiagramID; c.Update();')
            if ret:
                w('try { c.MiscData(3); } catch (e) {}')
        Y = lambda k: 133 + (k - 1) * 35.5
        for tipo, parts_f in U.FRAGMENTOS.get(n, []):
            a0, b0 = parts_f[0][1], parts_f[-1][2]
            top, bot = int(Y(a0) - 24), int(Y(b0) + 17)
            w(f'var fr = ps.Elements.AddNew("", "InteractionFragment"); fr.Subtype = {SUB[tipo]}; fr.Update();')
            for g, a1, b1 in parts_f:
                tam = int((Y(b1) + 17) - (Y(a1) - 24 if a1 == a0 else Y(a1) - 17))
                w(f'var pt = fr.Partitions.AddNew({js(g)}, ""); pt.Size = {tam}; fr.Update();')
            w(f'poner({d.v}, fr, 10, {top}, {len(parts) * 170 + 10}, {bot - top});')
        d.exportar()
        comunicacion(n, parts, msgs)


def corto(txt):
    t = txt.split(" (")[0] if txt.startswith(("GET", "POST", "PUT", "DELETE")) else txt
    return t if len(t) <= 36 else t[:34] + "…"


def comunicacion(n, parts, msgs):
    """Comunicación: objetos en rejilla (árbol BFS), enlaces rectos y mensajes numerados."""
    pares = {}
    for k, (a, b, txt, ret) in enumerate(msgs):
        clave = (a, a) if a == b else tuple(sorted((a, b)))
        pares.setdefault(clave, []).append((k + 1, txt, a, b))
    vecinos = {}
    for (a, b) in pares:
        if a != b:
            vecinos.setdefault(a, set()).add(b)
            vecinos.setdefault(b, set()).add(a)
    celda, usadas, arbol, cola = {0: (0, 0)}, {(0, 0)}, set(), [0]
    while cola:
        u = cola.pop(0)
        for v in sorted(vecinos.get(u, [])):
            if v in celda:
                continue
            c0, r0 = celda[u]
            for dc, dr in ((1, 0), (0, 1), (0, -1), (-1, 0)):
                if (c0 + dc, r0 + dr) not in usadas:
                    celda[v] = (c0 + dc, r0 + dr)
                    usadas.add(celda[v])
                    arbol.add(tuple(sorted((u, v))))
                    cola.append(v)
                    break
    for i in range(len(parts)):
        if i not in celda:
            libre = next((c, r) for r in range(0, 9) for c in range(0, 9) if (c, r) not in usadas)
            celda[i] = libre
            usadas.add(libre)
    cmin, rmin = min(c for c, _ in usadas), min(r for _, r in usadas)
    rmax = max(r for _, r in usadas)
    COL, FIL, BW, BH = 560, 300, 170, 50
    d = Diag("ps", f"CU{n}. {NOMBRE_CU[n]} (comunicación)", "Collaboration", f"com_cu{n}")
    w("var ob = [];")
    for i, (nom, tipo) in enumerate(parts):
        c, r_ = celda[i]
        x, y = 60 + (c - cmin) * COL, 80 + (r_ - rmin) * FIL
        if tipo == "Actor":
            w(f'ob[{i}] = elemento(ps, {js(nom)}, "Actor");')
            d.poner(f"ob[{i}]", x + BW // 2 - 25, y - 20, 50, 90, i)
        else:
            w(f'ob[{i}] = elemento(ps, {js(":" + nom)}, "Object");')
            d.poner(f"ob[{i}]", x, y, BW, BH, i)
    abajo = 80 + (rmax - rmin) * FIL + BH + 90
    extra = 0

    def flecha(m):
        _, _, s, t = m
        ca, cb = celda[s], celda[t]
        if ca[1] == cb[1]:
            return "→" if cb[0] > ca[0] else "←"
        if ca[0] == cb[0]:
            return "↓" if cb[1] > ca[1] else "↑"
        return "→" if cb[0] > ca[0] else "←"

    for (a, b), ms in pares.items():
        if a == b:
            texto = "\n".join(f"{m[0]}: {corto(m[1])}" for m in ms)
            x, y, bw, bh = d.pos[a]
            conectar(f"ob[{a}]", f"ob[{a}]", "Association", texto, etiqueta=(60, -40))
            continue
        texto = "\n".join(f"{m[0]}: {corto(m[1])} {flecha(m)}" for m in ms)
        ca, cb = celda[a], celda[b]
        if (a, b) in arbol:
            anchoet = max(len(t) for t in texto.split("\n")) * 6 + 10
            et = derecha_de(texto) if ca[0] == cb[0] else (225 - anchoet // 2, -(13 * len(ms)) // 2 - 10)
            conectar(f"ob[{a}]", f"ob[{b}]", "Association", texto, etiqueta=et)
        else:
            y = abajo + extra * 70
            conectar(f"ob[{a}]", f"ob[{b}]", "Association", texto,
                     ruta=[(d.cx(a) + 35, y), (d.cx(b) - 35, y)])
            extra += 1
    d.exportar()


# ====================================================================== estados
def estados():
    w('var pEst = paquete(raiz, "Diagramas de estado");')
    for n, (lista, trans) in U.ESTADOS.items():
        nodos, aristas = list(lista), []
        for s in ["inicio"] + lista:
            sal = [(a, b, e) for a, b, e in trans if a == s]
            guard = [t for t in sal if "[" in t[2]]
            if len(guard) >= 2 or any(t[0] == t[1] for t in guard):
                ch = f"dec_{s}"
                nodos.append(ch)
                evs = {t[2].split("[")[0].strip() for t in guard}
                ev = evs.pop() if len(evs) == 1 else ""
                aristas.append((s, ch, ev))
                for a, b, e in guard:
                    resto = e.split("[", 1)[1]
                    aristas.append((ch, b, "[" + resto))
                aristas += [t for t in sal if t not in guard]
            else:
                aristas += sal
        internas = [(a, e) for a, b, e in aristas if a == b]
        aristas = [t for t in aristas if t[0] != t[1]]
        cam, cur = ["inicio"], "inicio"
        while True:
            nx = [b for a, b, e in aristas if a == cur and b not in cam and b != "fin"]
            if not nx:
                break
            cur = nx[0]
            cam.append(cur)
        FILA = 125
        pos = {e: (0, k) for k, e in enumerate(cam)}
        ocup = set(pos.values())
        pendientes = [e for e in nodos if e not in pos]
        while pendientes:
            e = next((e for e in pendientes if any(b == e and a in pos for a, b, _ in aristas)), pendientes[0])
            pendientes.remove(e)
            ant = [pos[a] for a, b, _ in aristas if b == e and a in pos]
            fila = ant[0][1] if ant else 1
            col = ant[0][0] + 1 if ant else 1
            col = max(1, min(col, 2))
            while (col, fila) in ocup:
                if col < 2:
                    col += 1
                else:
                    col, fila = 1, fila + 1
            pos[e] = (col, fila)
            ocup.add((col, fila))
        if n == 45:
            pos = {"inicio": (1, 0), "Dosis pendiente": (1, 1), "Reconociendo": (1, 2), "dec_Reconociendo": (1, 3),
                   "Toma verificada": (1, 4), "Alerta": (0, 3), "Registro manual": (2, 3)}
            ocup = set(pos.values())
        finales = [a for a, b, _ in aristas if b == "fin"]
        XC = {0: 300, 1: 700, 2: 1080}
        w(f'var pe = paquete(pEst, {js(f"CU{n}")});')
        d = Diag("pe", f"CU{n}. {NOMBRE_CU[n]}", "Statechart", f"est_cu{n}")
        w("var st = {};")
        for e, (c, f) in pos.items():
            cx, cy = XC[c], 60 + f * FILA
            if e == "inicio":
                w('st["inicio"] = elemento(pe, "Inicio", "StateNode"); st["inicio"].Subtype = 3; st["inicio"].Update();')
                g = (cx - 12, cy - 12, 24, 24)
            elif e.startswith("dec_"):
                w(f'st[{js(e)}] = elemento(pe, " ", "StateNode"); st[{js(e)}].Subtype = 11; st[{js(e)}].Update();')
                g = (cx - 20, cy - 20, 40, 40)
            else:
                w(f'st[{js(e)}] = elemento(pe, {js(e)}, "State");')
                tiene = [ev for a, ev in internas if a == e]
                for ev in tiene:
                    w(f'var mi = st[{js(e)}].Methods.AddNew({js(ev)}, ""); mi.Stereotype = "do"; mi.Update(); st[{js(e)}].Methods.Refresh();')
                alto = 76 if tiene else 56
                g = (cx - 100, cy - alto // 2, 200, alto)
            d.poner(f"st[{js(e)}]", *g, clave=e)
        fin_de = {}
        ymax = max(f for c, f in pos.values())
        for k, a in enumerate(finales):
            c, f = pos[a]
            libre = not any(c2 == c and f2 > f for c2, f2 in pos.values())
            ff = f + 1 if libre else ymax + 1
            while (c, ff) in ocup:
                ff += 1
            ocup.add((c, ff))
            clave = f"fin{k}"
            w(f'st[{js(clave)}] = elemento(pe, "Fin", "StateNode"); st[{js(clave)}].Subtype = 4; st[{js(clave)}].Update();')
            d.poner(f"st[{js(clave)}]", XC[c] - 12, 60 + ff * FILA - 12, 24, 24, clave)
            fin_de[a] = clave
            pos[clave] = (c, ff)
        izq, der = 0, 0
        xder = max(XC[c] for c, _ in pos.values()) + 100 + 50
        for a, b, ev in aristas:
            b = fin_de[a] if b == "fin" else b
            (ca, fa), (cb, fb) = pos[a], pos[b]
            src, dst = f"st[{js(a)}]", f"st[{js(b)}]"
            libre_v = not any(c2 == ca and min(fa, fb) < f2 < max(fa, fb) for c2, f2 in pos.values())
            libre_h = not any(f2 == fa and min(ca, cb) < c2 < max(ca, cb) for c2, f2 in pos.values())
            if ca == cb and fb > fa and libre_v:
                conectar(src, dst, "StateFlow", ev, etiqueta=derecha_de(ev) if ev else None)
            elif fa == fb and libre_h:
                conectar(src, dst, "StateFlow", ev)
            elif ca != cb and fb < fa and not any(c2 == ca and fb <= f2 < fa for c2, f2 in pos.values()):
                conectar(src, dst, "StateFlow", ev, ruta=[(XC[ca], d.cy(b))], etiqueta=(-60, 0) if ev else None)
            elif ca != cb and fb > fa and not any(
                    (c2 == ca and fa < f2 <= fb) or (f2 == fb and min(ca, cb) < c2 < max(ca, cb))
                    for c2, f2 in pos.values()):
                conectar(src, dst, "StateFlow", ev, ruta=[(XC[ca], d.cy(b))])
            elif ca != cb and fb > fa and not any(
                    (f2 == fa and min(ca, cb) < c2 < max(ca, cb)) or (c2 == cb and fa <= f2 < fb)
                    for c2, f2 in pos.values()):
                conectar(src, dst, "StateFlow", ev, ruta=[(XC[cb], d.cy(a))])
            elif ca == cb == 0:
                xl = 200 - 40 - 35 * izq
                izq += 1
                et = (-(len(ev) * 6 + 10) // 2 - 8, 0) if ev else None
                conectar(src, dst, "StateFlow", ev, ruta=[(xl, d.cy(a)), (xl, d.cy(b))], etiqueta=et)
            else:
                xl = xder + 40 * der
                der += 1
                xb, yb, wb, hb = d.pos[b]
                ytop = yb - 24
                conectar(src, dst, "StateFlow", ev,
                         ruta=[(xl, d.cy(a)), (xl, ytop), (d.cx(b) + min(45, wb / 2 - 5), ytop)])
        d.exportar()


# ====================================================================== datos
def datos():
    w('var pDat = paquete(raiz, "Diseño de datos"); var ent = {};')
    d = Diag("pDat", "Modelo de datos del Sprint 5", "Logical", "datos")
    E = X.ENTIDADES
    alto = lambda nom: 40 + 15 * len(E[nom])
    hijosP = ["Consentimiento", "VerificacionIdentidad", "MedicionArticular", "ConsultaAsincrona",
              "AnalisisTos", "TomaMedicamento", "IntercambioFhir"]
    hijosC = ["SignoVital", "CapturaAnotada", "RiesgoInasistencia", "EntradaSalaEspera"]
    BW, PW, CW, PY, CY, HY = 190, 760, 760, 480, 740, 1010
    pos = {"PlantillaConsentimiento": (30, 40)}
    for i, nom in enumerate(hijosP):
        pos[nom] = (30 + (i + 1) * 225, 40)
    pos.update({"Clinica": (30, PY), "Paciente": (330, PY), "Medico": (30, CY), "Consulta": (330, CY),
                "AlertaEpidemiologica": (30, HY)})
    for j, nom in enumerate(hijosC):
        pos[nom] = (330 + j * 225, HY)
    ancho = {"Paciente": PW, "Consulta": CW}
    for nom, (x, y) in pos.items():
        est = "existente" if nom in ("Clinica", "Paciente", "Medico", "Consulta") else "tabla"
        w(f'ent[{js(nom)}] = elemento(pDat, {js(nom)}, "Class", {js(est)}); atributos(ent[{js(nom)}], {js(E[nom])});')
        d.poner(f"ent[{js(nom)}]", x, y, ancho.get(nom, BW), alto(nom), nom)

    def asoc(a, b, ruta=None):
        c = conectar(f"ent[{js(a)}]", f"ent[{js(b)}]", "Association", ruta=ruta)
        w(f'multiplicidad({c}, "1", "0..*");')

    fondo = max(40 + alto(h) for h in hijosP)
    entradas = [330 + 60 + k * (PW - 120) / 6 for k in range(7)]
    distancias = [abs(pos[h][0] + BW / 2 - entradas[k]) for k, h in enumerate(hijosP)]
    orden = sorted(range(7), key=lambda k: distancias[k])
    for rango, k in enumerate(orden):
        nom = hijosP[k]
        nivel = fondo + 35 + rango * (PY - fondo - 70) / 6
        asoc("Paciente", nom, ruta=[(entradas[k], nivel), (pos[nom][0] + BW / 2, nivel)])
    asoc("PlantillaConsentimiento", "Consentimiento")
    asoc("Clinica", "Paciente")
    asoc("Clinica", "Medico")
    asoc("Paciente", "Consulta")
    asoc("Medico", "Consulta")
    asoc("Clinica", "AlertaEpidemiologica", ruta=[(12, PY + 30), (12, HY + 30)])
    salidas = [330 + 60 + k * (CW - 120) / 3 for k in range(4)]
    bajo = CY + alto("Consulta")
    dist = [abs(pos[h][0] + BW / 2 - salidas[k]) for k, h in enumerate(hijosC)]
    orden = sorted(range(4), key=lambda k: dist[k])
    for rango, k in enumerate(orden):
        nom = hijosC[k]
        nivel = HY - 30 - rango * (HY - bajo - 60) / 3
        asoc("Consulta", nom, ruta=[(salidas[k], nivel), (pos[nom][0] + BW / 2, nivel)])
    d.exportar()


# ====================================================================== navegación
def navegacion():
    w('var pNav = paquete(raiz, "Navegación");')
    for n, pantallas in N.NAV_CU.items():
        w(f'var g = paquete(pNav, {js(f"CU{n}")});')
        d = Diag("g", f"Navegación CU{n}. {NOMBRE_CU[n]}", "Logical", f"nav_cu{n}")
        w(f'{d.v}.ExtendedStyle = "OpParams=3;"; {d.v}.Update(); var vs = [];')
        alto = 60 + 16 * max(len(o) for _, o in pantallas)
        for i, (nom, ops) in enumerate(pantallas):
            w(f'vs[{i}] = elemento(g, {js(nom)}, "Class", "vista"); operaciones(vs[{i}], {js(ops)});')
            d.poner(f"vs[{i}]", 30 + i * 290, 40, 210, alto, i)
        for i in range(len(pantallas) - 1):
            conectar(f"vs[{i}]", f"vs[{i + 1}]", "Association")
        d.exportar()


# ====================================================================== despliegue y paquetes
def arquitectura():
    w('var pArq = paquete(raiz, "Arquitectura"); var nd = {};')
    d = Diag("pArq", "Diagrama de despliegue", "Deployment", "despliegue")

    def nodo(clave, padre, nom, tipo, est, x, y, ww, hh):
        fn = f'elemento(pArq, {js(nom)}, "{tipo}", {js(est)})' if padre is None else \
             f'hijo(nd[{js(padre)}], {js(nom)}, "{tipo}", {js(est)})'
        w(f'nd[{js(clave)}] = {fn};')
        d.poner(f"nd[{js(clave)}]", x, y, ww, hh, clave)

    nodo("srv", None, "Servidor Render", "Device", "device", 420, 30, 580, 620)
    nodo("prx", "srv", "Proxy TLS de Render :443", "Artifact", "artifact", 460, 85, 500, 60)
    nodo("ee", "srv", "Python 3.12 + Uvicorn", "ExecutionEnvironment", "executionEnvironment", 460, 180, 500, 440)
    nodo("api", "ee", "api-fastapi :8000", "Artifact", "artifact", 500, 250, 420, 90)
    nodo("ia", "ee", "inferencia-ia (ONNX, scikit-learn, YOLO)", "Artifact", "artifact", 500, 420, 420, 90)
    nodo("ver", None, "Vercel", "Device", "device", 30, 200, 300, 260)
    nodo("cdn", "ver", "CDN estática", "ExecutionEnvironment", "executionEnvironment", 55, 255, 250, 180)
    nodo("spa", "cdn", "frontend-angular (dist)", "Artifact", "artifact", 80, 320, 200, 70)
    nodo("pc", None, "PC del médico", "Device", "device", 200, 820, 330, 220)
    nodo("nav", "pc", "Navegador web", "ExecutionEnvironment", "executionEnvironment", 225, 875, 280, 140)
    nodo("spa2", "nav", "SPA Angular + MediaPipe", "Artifact", "artifact", 250, 935, 230, 60)
    nodo("cel", None, "Celular del paciente", "Device", "device", 880, 820, 330, 220)
    nodo("os", "cel", "Android / iOS", "ExecutionEnvironment", "executionEnvironment", 905, 875, 280, 140)
    nodo("apk", "os", "app-flutter (APK / IPA) + ML Kit", "Artifact", "artifact", 930, 935, 230, 60)
    for k, (clave, nom, art) in enumerate([("neon", "Neon", "PostgreSQL 16"), ("r2", "Cloudflare R2", "bucket de archivos"),
                                           ("fcm", "Firebase Cloud Messaging / SMS", "notificaciones"),
                                           ("fhir", "Servidor HL7 FHIR", "HAPI FHIR R4")]):
        y = 50 + k * 150
        nodo(clave, None, nom, "Node", "external", 1300, y, 280, 120)
        nodo(clave + "a", clave, art, "Artifact", "database" if clave == "neon" else "artifact", 1330, y + 45, 220, 55)
    for a, b, t in [("srv", "neon", "TCP :5432 (TLS)"), ("srv", "r2", "HTTPS :443 (S3)"),
                    ("srv", "fcm", "HTTPS :443"), ("srv", "fhir", "HTTPS :443 (opcional)")]:
        conectar(f"nd[{js(a)}]", f"nd[{js(b)}]", "CommunicationPath", t, ruta=[(1150, d.cy(b)), (1150, d.cy(b))],
                 etiqueta=(0, -12))
    for a, b, t, x in [("pc", "ver", "HTTPS :443", 265), ("pc", "srv", "HTTPS / WSS :443", 470),
                       ("cel", "srv", "HTTPS / WSS :443", 950)]:
        conectar(f"nd[{js(a)}]", f"nd[{js(b)}]", "CommunicationPath", t, ruta=[(x, 735), (x, 735)],
                 etiqueta=derecha_de(t))
    conectar('nd["pc"]', 'nd["cel"]', "CommunicationPath", "WebRTC SRTP/UDP (STUN/TURN :3478)",
             ruta=[(700, 930), (700, 930)], etiqueta=(0, -12))
    d.exportar()

    d = Diag("pArq", "Diagrama de paquetes por capas", "Package", "paquetes")
    w("var cap = {};")
    capas = [("Capa específica de la aplicación", "subsystem", ["medical_records", "appointments", "communications", "ai_assistant"]),
             ("Capa general de la aplicación", "subsystem", ["auth", "analytics", "tenants", "payments"]),
             ("Capa intermedia", "middleware", ["FastAPI / SQLAlchemy", "Angular / Flutter", "MediaPipe / ML Kit", "ONNX / scikit-learn / YOLO"]),
             ("Capa de software del sistema", "system software", ["PostgreSQL (Neon)", "Linux (Render)", "Android / iOS", "Navegador web"])]
    for i, (capa, est, subs) in enumerate(capas):
        w(f'cap[{i}] = paquete(pArq, {js(capa)}); var pe = cap[{i}].Element; pe.Stereotype = {js(est)}; pe.Update();')
        d.poner("pe", 30, 30 + i * 200, 900, 140, f"c{i}")
        for k, s in enumerate(subs):
            w(f'var sp = paquete(cap[{i}], {js(s)});')
            d.poner("sp.Element", 50 + k * 220, 75 + i * 200, 200, 80, f"s{i}{k}")
    for i in range(3):
        conectar(f"cap[{i}].Element", f"cap[{i + 1}].Element", "Dependency", "", "use")
    d.exportar()


def generar():
    for f in (casos_de_uso, paquetes_cu, secuencias, estados, datos, navegacion, arquitectura):
        if not SOLO or f.__name__ in SOLO:
            f()
    w('r.CloseFile(); r.Exit(); WScript.Echo(exportados.join("\\n"));')
    cuerpo = "\n".join("LN=%d; %s" % (k, t) for k, t in enumerate("\n".join(L).split("\n")))
    return (CAB + "var LN=0;\ntry {\n" + cuerpo +
            "\n} catch (e) { LOG.WriteLine('ERROR ' + e.message + ' en linea ' + LN); "
            "WScript.Echo('ERROR ' + e.message + ' linea ' + LN); r.CloseFile(); r.Exit(); }")


if __name__ == "__main__":
    os.makedirs(os.path.join(BOTTLE, "img"), exist_ok=True)
    codigo = generar().encode("ascii", "backslashreplace").decode("ascii")
    with open(os.path.join(BOTTLE, "sprint5.js"), "w", encoding="ascii") as f:
        f.write(codigo)
    print("Script escrito:", len(codigo), "bytes")
