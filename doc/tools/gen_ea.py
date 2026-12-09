"""Genera un script JScript que construye el modelo UML 2.5 del Sprint 5 en
Enterprise Architect (vía COM) y exporta cada diagrama a PNG.

Uso (desde doc/):  python3 tools/gen_ea.py && tools/ea_run.sh
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import datos_sprint5 as D  # noqa: E402
import datos_uml as U  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
BOTTLE = os.path.expanduser("~/Library/Application Support/CrossOver/Bottles/ea-sig/drive_c/telemed")
WIN_DIR = "C:\\\\telemed"

NOMBRE_CU = {c[0]: c[1] for c in D.CASOS_USO}
ACTORES_CU = {c[0]: [a.strip() for a in c[3].split(",")] for c in D.CASOS_USO}
PAQ_CU = {c[0]: c[2] for c in D.CASOS_USO}

# Relaciones con casos de uso existentes: (cu_nuevo, cu_existente, nombre, estereotipo)
EXISTENTES = {
    14: "CU14 Ejecutar teleconsulta médica remota", 9: "CU09 Gestionar fichas",
    28: "CU28 Gestionar HCE", 17: "CU17 Gestionar tratamientos", 20: "CU20 Recibir notificaciones",
    7: "CU07 Lista de espera", 3: "CU03 Gestionar perfil de pacientes", 21: "CU21 Bitácora de auditoría",
}
RELACIONES = [(14, 37, "include"), (38, 14, "extend"), (39, 3, "include"), (40, 14, "extend"),
              (41, 14, "extend"), (41, 9, "include"), (42, 28, "include"), (43, 20, "include"),
              (45, 17, "include"), (46, 20, "include"), (46, 7, "include"), (48, 37, "include"),
              (48, 21, "include")]

# Modelo de datos (clases persistentes nuevas) - atributos "nombre: tipo"
ENTIDADES = {
    "Clinica": ["id: int", "nombre: str"],
    "Paciente": ["id: int", "id_clinica: int", "ci: str", "estado_verificacion: str"],
    "Medico": ["id: int", "id_clinica: int", "matricula: str"],
    "Consulta": ["id: int", "id_clinica: int", "id_paciente: int", "id_medico: int", "fecha: datetime"],
    "PlantillaConsentimiento": ["id: int", "id_clinica: int", "tipo: str", "version: int", "texto: str", "vigente: bool"],
    "Consentimiento": ["id: int", "id_clinica: int", "id_paciente: int", "id_plantilla: int", "estado: str",
                       "firma_url: str", "sello_sha256: str", "dispositivo: str", "firmado_en: datetime", "revocado_en: datetime"],
    "EntradaSalaEspera": ["id: int", "id_clinica: int", "id_cita: int", "resultado_prueba: json", "estado: str", "ingreso_en: datetime"],
    "VerificacionIdentidad": ["id: int", "id_clinica: int", "id_paciente: int", "similitud: float", "intentos: int", "estado: str", "revisado_por: int"],
    "SignoVital": ["id: int", "id_clinica: int", "id_consulta: int", "frecuencia_cardiaca: int", "frecuencia_respiratoria: int", "calidad: float"],
    "CapturaAnotada": ["id: int", "id_clinica: int", "id_consulta: int", "imagen_url: str", "creado_en: datetime"],
    "MedicionArticular": ["id: int", "id_clinica: int", "id_paciente: int", "articulacion: str", "angulo_max: float", "medido_en: datetime"],
    "ConsultaAsincrona": ["id: int", "id_clinica: int", "id_paciente: int", "descripcion: str", "prioridad: str",
                          "confianza_ia: float", "plazo: datetime", "estado: str", "respuesta: str"],
    "AnalisisTos": ["id: int", "id_clinica: int", "id_paciente: int", "audio_url: str", "clase: str", "confianza: float"],
    "TomaMedicamento": ["id: int", "id_clinica: int", "id_tratamiento: int", "medicamento_detectado: str", "tipo: str", "tomada_en: datetime"],
    "RiesgoInasistencia": ["id: int", "id_clinica: int", "id_cita: int", "probabilidad: float", "nivel: str", "calculado_en: datetime"],
    "AlertaEpidemiologica": ["id: int", "id_clinica: int", "codigo_cie: str", "semana: date", "casos: int", "umbral: float", "estado: str"],
    "IntercambioFhir": ["id: int", "id_clinica: int", "id_paciente: int", "direccion: str", "institucion: str", "bundle_url: str"],
}
REL_DATOS = [("Clinica", "Paciente"), ("Clinica", "Medico"), ("Paciente", "Consulta"), ("Medico", "Consulta"),
             ("PlantillaConsentimiento", "Consentimiento"), ("Paciente", "Consentimiento"),
             ("Paciente", "VerificacionIdentidad"), ("Consulta", "SignoVital"), ("Consulta", "CapturaAnotada"),
             ("Paciente", "MedicionArticular"), ("Paciente", "ConsultaAsincrona"), ("Paciente", "AnalisisTos"),
             ("Paciente", "TomaMedicamento"), ("Consulta", "RiesgoInasistencia"), ("Clinica", "AlertaEpidemiologica"),
             ("Paciente", "IntercambioFhir"), ("Consulta", "EntradaSalaEspera")]

# Lógica de negocio: servicios por paquete con operaciones
SERVICIOS = {
    "P1": {"ConsentimientoService": ["firmar(dto, usuario): Consentimiento", "revocar(id, motivo)", "exigir_vigente(id_paciente, tipo)", "sellar(contenido, firma): str"],
           "SalaEsperaService": ["ingresar(id_cita, prueba)", "admitir(id_cita): Sesion", "salir(id_cita)"],
           "VerificacionService": ["verificar(doc, selfie, id_paciente)", "aprobar_manual(id)", "rechazar_manual(id, motivo)"]},
    "P2": {"RppgService": ["estimar(senal_rgb, fps): SignoVital", "algoritmo_pos(senal)", "calidad(senal): float"],
           "AnotacionService": ["guardar_captura(id_consulta, png)"],
           "MovilidadService": ["registrar(id_paciente, articulacion, angulo)", "evolucion(id_paciente, articulacion)"]},
    "P3": {"ConsultaAsincronaService": ["crear(dto)", "clasificar(fotos): Prioridad", "responder(id, texto)", "vencidas()"],
           "TosService": ["analizar(audio): AnalisisTos", "detectar_tos(audio): bool"],
           "VerificacionMedicamentoService": ["detectar(foto)", "verificar_toma(id_paciente, foto)"]},
    "P4": {"InasistenciaService": ["calcular_riesgos(fecha)", "recordatorio_reforzado(cita)", "reasignar(cita)"],
           "EpidemiologiaService": ["detectar_brotes(semana)", "panel(id_clinica)"],
           "FhirService": ["exportar(id_paciente): Bundle", "importar(bundle)", "validar(bundle)"]},
}
INTERFACES_IA = {"MotorInferencia": ["cargar_modelos()", "predecir(modelo, entrada)"]}

# Navegación: vistas por rol (nombre: operaciones)
NAVEGACION = {
    "VistaPaciente (móvil)": {
        "Home paciente": ["misCitas()", "misConsentimientos()", "consultaAsincrona()", "misTratamientos()"],
        "Consentimiento": ["leer()", "firmar()", "revocar()"],
        "PruebaDispositivos": ["probarCamara()", "probarMicrofono()", "probarRed()"],
        "SalaEspera": ["esperar()", "salir()"],
        "VerificarIdentidad": ["capturarDocumento()", "capturarSelfie()"],
        "ConsultaFotos": ["adjuntar()", "enviar()", "verRespuesta()"],
        "GrabarTos": ["grabar()", "verResultado()"],
        "VerificarPastilla": ["mostrar()", "confirmar()"],
        "MovilidadCasa": ["seleccionar()", "medir()"],
    },
    "VistaMédico (web)": {
        "Home médico": ["salaEspera()", "bandejaAsincrona()", "panelEpidemiologico()"],
        "PanelSalaEspera": ["admitir()"],
        "Teleconsulta (CU14)": ["medirSignos()", "anotar()", "medirMovilidad()", "verTos()"],
        "BandejaAsincrona": ["ordenarPorPrioridad()", "responder()"],
        "ExportarFHIR": ["exportar()"],
    },
    "VistaAdministrador (web)": {
        "Home administrador": ["riesgoInasistencia()", "epidemiologia()", "fhir()"],
        "PanelRiesgo": ["filtrar()", "reasignar()"],
        "PanelEpidemiologico": ["verAlertas()", "marcarAtendida()"],
        "ImportarFHIR": ["subirBundle()"],
        "RevisionIdentidad": ["aprobar()", "rechazar()"],
    },
}


def js_str(s):
    return json.dumps(s, ensure_ascii=True)


def generar():
    L = []
    w = L.append
    w(r"""// Generado por tools/gen_ea.py - no editar a mano
var r = new ActiveXObject("EA.Repository");
if (!r.OpenFile("%s\\sprint5.qea")) { WScript.Echo("No se pudo abrir"); WScript.Quit(1); }
var proj = r.GetProjectInterface();
var modelo = r.Models.GetAt(0);
// Limpia ejecuciones anteriores
for (var i = modelo.Packages.Count - 1; i >= 0; i--) { modelo.Packages.DeleteAt(i, true); }
modelo.Packages.Refresh();
var raiz = paquete(modelo, "Sprint 5 - Teleconsulta segura, accesible e inteligente");
var exportados = [];
function paquete(padre, nombre) { var p = padre.Packages.AddNew(nombre, ""); p.Update(); padre.Packages.Refresh(); return p; }
function diagrama(p, nombre, tipo) { var d = p.Diagrams.AddNew(nombre, tipo); d.Update(); return d; }
function elemento(p, nombre, tipo, estereo) {
  var e = p.Elements.AddNew(nombre, tipo); if (estereo) e.Stereotype = estereo; e.Update(); return e; }
function poner(d, e, l, t, w, h) {
  var o = d.DiagramObjects.AddNew("l=" + l + ";r=" + (l + w) + ";t=" + t + ";b=" + (t + h) + ";", "");
  o.ElementID = e.ElementID; o.Update(); return o; }
function conectar(a, b, tipo, nombre, estereo) {
  var c = a.Connectors.AddNew(nombre || "", tipo); c.SupplierID = b.ElementID;
  if (estereo) c.Stereotype = estereo; c.Update(); return c; }
function atributos(e, lista) {
  for (var i = 0; i < lista.length; i++) { var par = lista[i].split(": ");
    var a = e.Attributes.AddNew(par[0], par[1] || ""); a.Visibility = "Private"; a.Update(); } e.Attributes.Refresh(); }
function operaciones(e, lista) {
  for (var i = 0; i < lista.length; i++) { var par = lista[i].split("): ");
    var nom = par[0].split("(")[0]; var o = e.Methods.AddNew(nom, par.length > 1 ? par[1] : "void"); o.Update();
    var args = lista[i].substring(lista[i].indexOf("(") + 1, lista[i].indexOf(")")).split(", ");
    for (var k = 0; k < args.length; k++) { if (args[k]) { var an = args[k]; var ty = "str";
      if (/^id/.test(an)) ty = "int"; else if (/^(foto|fotos|audio|png|doc|selfie|senal)/.test(an)) ty = "bytes";
      else if (an == "fps") ty = "float"; else if (an == "angulo") ty = "float"; else if (an == "fecha" || an == "semana") ty = "date";
      else if (an == "dto") ty = "DTO"; else if (an == "bundle") ty = "Bundle"; else if (an == "cita") ty = "Cita"; else if (an == "usuario") ty = "Usuario";
      else if (an == "prueba") ty = "dict"; else if (an == "modelo") ty = "str"; else if (an == "entrada") ty = "ndarray";
      var pa = o.Parameters.AddNew(an, ty); pa.Update(); } } o.Parameters.Refresh();
    o.Update(); } e.Methods.Refresh(); }
var LOG = new ActiveXObject("Scripting.FileSystemObject").CreateTextFile("C:\\telemed\\log.txt", true);
function exportar(d, archivo, auto) { LOG.WriteLine("exp " + archivo);
  d.DiagramObjects.Refresh(); d.Update();
  if (auto) proj.LayoutDiagramEx(d.DiagramGUID, 4, 4, 30, 30, false);
  d.DiagramLinks.Refresh();
  for (var i = 0; i < d.DiagramLinks.Count; i++) { var lk = d.DiagramLinks.GetAt(i);
    if (d.Type != "Sequence" && d.Type != "Use Case") { var peine = archivo.indexOf("nav_") == 0;
    if (archivo == "datos") { var cn = r.GetConnectorByID(lk.ConnectorID); var cl = r.GetElementByID(cn.ClientID).Name; peine = (cl == "Paciente" || cl == "Consulta"); }
    lk.Style = peine ? "Mode=3;TREE=V;" : "Mode=3;TREE=OS;"; lk.Update(); } }
  r.ReloadDiagram(d.DiagramID);
  var ok = proj.PutDiagramImageToFile(d.DiagramGUID, "%s\\img\\" + archivo + ".png", 1);
  exportados.push(archivo + "=" + ok); }
""" % (WIN_DIR, WIN_DIR))

    # ---------- Casos de uso ----------
    w('var pCU = paquete(raiz, "Casos de uso");')
    w("var act = {}; var cu = {}; var ex = {};")
    for a in ["Paciente", "Médico", "Administrador", "Recepción"]:
        w(f'act[{js_str(a)}] = elemento(pCU, {js_str(a)}, "Actor");')
    for n, nom in NOMBRE_CU.items():
        w(f'cu[{n}] = elemento(pCU, {js_str(f"CU{n} {nom}")}, "UseCase");')
    for n, nom in EXISTENTES.items():
        w(f'ex[{n}] = elemento(pCU, {js_str(nom)}, "UseCase", "existente");')
    for n, actores in ACTORES_CU.items():
        for a in actores:
            a = a.replace("Recepción", "Recepción")
            if a in ("Paciente", "Médico", "Administrador", "Recepción"):
                w(f'conectar(act[{js_str(a)}], cu[{n}], "UseCase");')
    for a_, b_, est in RELACIONES:
        src = f"cu[{a_}]" if a_ in NOMBRE_CU else f"ex[{a_}]"
        dst = f"cu[{b_}]" if b_ in NOMBRE_CU else f"ex[{b_}]"
        w(f'conectar({src}, {dst}, "Dependency", "", {js_str(est)});')
    for p, nombre in D.PAQUETES.items():
        cus = [n for n in NOMBRE_CU if PAQ_CU[n] == p]
        acts = sorted({a for n in cus for a in ACTORES_CU[n] if a in ("Paciente", "Médico", "Administrador", "Recepción")})
        exs = sorted({b for a_, b, _ in RELACIONES if a_ in cus and b in EXISTENTES} |
                     {a_ for a_, b, _ in RELACIONES if b in cus and a_ in EXISTENTES})
        w(f'var d = diagrama(pCU, {js_str(f"{p}. {nombre}")}, "Use Case");')
        izq = ["Paciente"] if "Paciente" in acts else acts[:1]
        der = [a for a in acts if a not in izq]
        filaex, usadas = {}, set()
        for n in exs:
            rel = [a_ if b_ == n else b_ for a_, b_, _ in RELACIONES if n in (a_, b_) and (a_ in cus or b_ in cus)]
            f = len(cus) * 2
            while f in usadas: f += 1
            usadas.add(f); filaex[n] = f
        alto = len(cus) * 140 + len(exs) * 100 + 60
        w(f'var lim = elemento(pCU, {js_str("Plataforma de Telemedicina - " + p)}, "Boundary"); poner(d, lim, 200, 20, 560, {alto});')
        for a in izq:
            w(f'poner(d, act[{js_str(a)}], 60, {alto // 2 - 30}, 50, 90);')
        for i, a in enumerate(der):
            w(f'poner(d, act[{js_str(a)}], 860, {60 + i * 170}, 50, 90);')
        for i, n in enumerate(cus):
            w(f'poner(d, cu[{n}], 240, {50 + i * 140}, 200, 80);')
        for n, f in filaex.items():
            w(f'poner(d, ex[{n}], 530, {55 + len(cus) * 140 + (f - len(cus) * 2) * 100}, 190, 70);')
        w(f'exportar(d, "uc_{p.lower()}", false);')

    # ---------- Secuencia ----------
    w('var pSeq = paquete(raiz, "Diagramas de secuencia");')
    for n, (parts, msgs) in U.SECUENCIAS.items():
        w(f'var ps = paquete(pSeq, {js_str(f"CU{n}")});')
        w(f'var d = diagrama(ps, {js_str(f"CU{n}. {NOMBRE_CU[n]}")}, "Sequence"); var ll = [];')
        for i, (nom, tipo) in enumerate(parts):
            t = {"Actor": "Actor", "Boundary": "Sequence", "Control": "Sequence", "Entity": "Sequence"}[tipo]
            est = {"Actor": "", "Boundary": "boundary", "Control": "control", "Entity": "entity"}[tipo]
            nom = nom if tipo == "Actor" else ":" + nom
            w(f'll[{i}] = elemento(ps, {js_str(nom)}, "{t}", {js_str(est)}); poner(d, ll[{i}], {30 + i * 170}, 30, 120, 60);')
        for k, (a, b, txt, ret) in enumerate(msgs):
            w(f'var c = conectar(ll[{a}], ll[{b}], "Sequence", {js_str(f"{k + 1}: {txt}")}); c.SequenceNo = {k + 1}; '
              f'c.DiagramID = d.DiagramID; c.Update();')
            if ret:
                w('try { c.MiscData(3); } catch (e) {} try { r.Execute("UPDATE t_connector SET PDATA4=\'1\' WHERE Connector_ID=" + c.ConnectorID); } catch (e) {}')
        SUB = {"alt": 0, "opt": 1, "loop": 4}
        Y = lambda k: 133 + (k - 1) * 35.5
        for tipo, parts_f in U.FRAGMENTOS.get(n, []):
            a0, b0 = parts_f[0][1], parts_f[-1][2]
            top, bot = int(Y(a0) - 24), int(Y(b0) + 17)
            w(f'var fr = ps.Elements.AddNew("", "InteractionFragment"); fr.Subtype = {SUB[tipo]}; fr.Update();')
            for g, a1, b1 in parts_f:
                tam = int((Y(b1) + 17) - (Y(a1) - 24 if a1 == a0 else Y(a1) - 17))
                w(f'var pt = fr.Partitions.AddNew({js_str(g)}, ""); pt.Size = {tam}; fr.Update();')
            w(f'poner(d, fr, 10, {top}, {len(parts) * 170 + 10}, {bot - top});')
        w(f'exportar(d, "seq_cu{n}", false);')

    # ---------- Estado ----------
    w('var pEst = paquete(raiz, "Diagramas de estado");')
    for n, (estados, trans) in U.ESTADOS.items():
        cam, cur = [], "inicio"
        while True:
            nx = [b for a, b, e in trans if a == cur and b not in cam and b not in ("fin", cur)]
            if not nx: break
            cam.append(nx[0]); cur = nx[0]
        pos = {e: (200, 100 + k * 120) for k, e in enumerate(cam)}
        lado = 0
        for e in estados:
            if e not in pos:
                ant = [a for a, b, _ in trans if b == e and a in pos]
                y = pos[ant[0]][1] if ant else 100 + lado * 120
                while any(abs(v[1] - y) < 60 and v[0] == 520 for v in pos.values()): y += 120
                pos[e] = (520, y); lado += 1
        yfin = max(v[1] for v in pos.values()) + 130
        w(f'var pe = paquete(pEst, {js_str(f"CU{n}")});')
        w(f'var d = diagrama(pe, {js_str(f"CU{n}. {NOMBRE_CU[n]}")}, "Statechart"); var st = {{}};')
        w('st["inicio"] = elemento(pe, "Inicio", "StateNode"); st["inicio"].Subtype = 3; st["inicio"].Update();')
        w('st["fin"] = elemento(pe, "Fin", "StateNode"); st["fin"].Subtype = 4; st["fin"].Update();')
        w('poner(d, st["inicio"], 280, 30, 20, 20);')
        for e in estados:
            x, y = pos[e]
            w(f'st[{js_str(e)}] = elemento(pe, {js_str(e)}, "State"); poner(d, st[{js_str(e)}], {x}, {y}, 180, 60);')
        w(f'poner(d, st["fin"], 280, {yfin}, 20, 20);')
        for a, b, ev in trans:
            w(f'conectar(st[{js_str(a)}], st[{js_str(b)}], "StateFlow", {js_str(ev)});')
        w(f'exportar(d, "est_cu{n}", false);')

    # ---------- Datos ----------
    w('var pDat = paquete(raiz, "Diseño de datos"); var ent = {};')
    w('var d = diagrama(pDat, "Modelo de datos del Sprint 5", "Logical");')
    filas = [["Consentimiento", "VerificacionIdentidad", "MedicionArticular", "ConsultaAsincrona", "AnalisisTos", "TomaMedicamento", "IntercambioFhir"],
             ["PlantillaConsentimiento", "Paciente", "Clinica", "Medico"],
             ["SignoVital", "CapturaAnotada", "AlertaEpidemiologica", "Consulta", "RiesgoInasistencia", "EntradaSalaEspera"]]
    for fi, fila in enumerate(filas):
        for ci, nom in enumerate(fila):
            attrs = ENTIDADES[nom]
            est = "existente" if nom in ("Clinica", "Paciente", "Medico", "Consulta") else "tabla"
            x = 30 + ci * 250 + (0 if fi == 0 else 250)
            y = 30 + fi * 330
            w(f'ent[{js_str(nom)}] = elemento(pDat, {js_str(nom)}, "Class", {js_str(est)}); atributos(ent[{js_str(nom)}], {js_str(attrs)}); '
              f'poner(d, ent[{js_str(nom)}], {x}, {y}, 200, {40 + 16 * len(attrs)});')
    for a, b in REL_DATOS:
        w(f'var c = conectar(ent[{js_str(a)}], ent[{js_str(b)}], "Association"); c.ClientEnd.Cardinality = "1"; '
          f'c.SupplierEnd.Cardinality = "0..*"; c.ClientEnd.Update(); c.SupplierEnd.Update(); c.Update();')
    w('exportar(d, "datos", false);')

    # ---------- Lógica de negocio (clases) ----------
    w('var pLog = paquete(raiz, "Lógica de negocio");')
    w('var motor = elemento(pLog, "MotorInferencia", "Interface"); operaciones(motor, %s);' % js_str(INTERFACES_IA["MotorInferencia"]))
    for p, servs in SERVICIOS.items():
        w(f'var d = diagrama(pLog, {js_str(f"Clases {p}. {D.PAQUETES[p]}")}, "Logical"); d.ExtendedStyle = "OpParams=3;"; d.Update(); poner(d, motor, 380, 40, 260, 90);')
        for i, (nom, ops) in enumerate(servs.items()):
            w(f'var s = elemento(pLog, {js_str(nom)}, "Class", "service"); operaciones(s, {js_str(ops)}); '
              f'poner(d, s, {40 + i * 340}, 240, 300, 150);')
            if p in ("P2", "P3") or nom in ("VerificacionService", "InasistenciaService"):
                w('conectar(s, motor, "Dependency", "usa");')
        w(f'exportar(d, "clases_{p.lower()}", false);')

    # ---------- Navegación ----------
    w('var pNav = paquete(raiz, "Navegación");')
    w('var login = elemento(pNav, "Iniciar sesión (CU01)", "Class", "vista"); operaciones(login, ["ingresar(credenciales)"]);')
    for gi, (grupo, vistas) in enumerate(NAVEGACION.items()):
        clave = ["paciente", "medico", "administrador"][gi]
        hijos = list(vistas.items())[1:]
        ancho = len(hijos) * 210
        cx = 30 + ancho // 2 - 100
        w(f'var g = paquete(pNav, {js_str(grupo)}); var d = diagrama(g, {js_str("Navegación " + grupo)}, "Logical"); d.ExtendedStyle = "OpParams=3;"; d.Update();')
        w(f'poner(d, login, {cx}, 20, 200, 70);')
        hv, ops = list(vistas.items())[0]
        w(f'var home = elemento(g, {js_str(hv)}, "Class", "vista"); operaciones(home, {js_str(ops)}); poner(d, home, {cx}, 150, 200, 110); conectar(login, home, "Association");')
        for i, (v, ops) in enumerate(hijos):
            w(f'var v = elemento(g, {js_str(v)}, "Class", "vista"); operaciones(v, {js_str(ops)}); poner(d, v, {30 + i * 210}, 340, 190, 110); conectar(home, v, "Association");')
        w(f'exportar(d, "nav_{clave}", false);')

    # ---------- Arquitectura: despliegue y paquetes ----------
    w('var pArq = paquete(raiz, "Arquitectura");')
    w('var d = diagrama(pArq, "Diagrama de despliegue", "Deployment"); var n = {};')
    def nodo(var, padre, nom, tipo, est, x, y, ww, hh):
        cont = "pArq" if padre is None else padre
        fn = "elemento" if padre is None else "hijo"
        w(f'n[{js_str(var)}] = {fn}({cont}, {js_str(nom)}, "{tipo}", {js_str(est)}); poner(d, n[{js_str(var)}], {x}, {y}, {ww}, {hh});')
    w('function hijo(pad, nom, tipo, est) { var e = pad.Elements.AddNew(nom, tipo); if (est) e.Stereotype = est; e.Update(); return e; }')
    nodo("srv", None, "Servidor Render", "Device", "device", 330, 30, 400, 540)
    nodo("prx", 'n["srv"]', "Proxy TLS de Render :443", "Artifact", "artifact", 360, 80, 340, 60)
    nodo("ee", 'n["srv"]', "Python 3.12 + Uvicorn", "ExecutionEnvironment", "", 360, 170, 340, 370)
    nodo("api", 'n["ee"]', "api-fastapi :8000", "Artifact", "artifact", 390, 230, 280, 80)
    nodo("ia", 'n["ee"]', "inferencia-ia (ONNX, scikit-learn, YOLO)", "Artifact", "artifact", 390, 360, 280, 80)
    nodo("ver", None, "Vercel", "Device", "device", 30, 200, 250, 220)
    nodo("cdn", 'n["ver"]', "CDN estática", "ExecutionEnvironment", "", 50, 250, 210, 150)
    nodo("spa", 'n["cdn"]', "frontend-angular (dist)", "Artifact", "artifact", 70, 310, 170, 60)
    nodo("pc", None, "PC del médico", "Device", "device", 30, 640, 300, 200)
    nodo("nav", 'n["pc"]', "Navegador web", "ExecutionEnvironment", "", 50, 690, 260, 130)
    nodo("spa2", 'n["nav"]', "SPA Angular + MediaPipe", "Artifact", "artifact", 70, 750, 220, 50)
    nodo("cel", None, "Celular del paciente", "Device", "device", 400, 640, 300, 200)
    nodo("os", 'n["cel"]', "Android / iOS", "ExecutionEnvironment", "", 420, 690, 260, 130)
    nodo("apk", 'n["os"]', "app-flutter (APK / IPA) + ML Kit", "Artifact", "artifact", 440, 750, 220, 50)
    for k, (var, nom, art) in enumerate([("neon", "Neon", "PostgreSQL 16"), ("r2", "Cloudflare R2", "bucket de archivos"),
                                         ("fcm", "Firebase Cloud Messaging / SMS", "notificaciones"), ("fhir", "Servidor HL7 FHIR", "HAPI FHIR R4")]):
        nodo(var, None, nom, "Node", "external", 830, 30 + k * 140, 260, 110)
        nodo(var + "a", f'n["{var}"]', art, "Artifact", "database" if var == "neon" else "artifact", 850, 70 + k * 140, 220, 50)
    for a, b, t in [("cel", "srv", "HTTPS / WSS :443"), ("pc", "ver", "HTTPS :443"), ("pc", "srv", "HTTPS / WSS :443"),
                    ("pc", "cel", "WebRTC SRTP/UDP (STUN/TURN :3478)"), ("srv", "neon", "TCP :5432 (TLS)"),
                    ("srv", "r2", "HTTPS :443 (S3)"), ("srv", "fcm", "HTTPS :443"), ("srv", "fhir", "HTTPS :443 (opcional)")]:
        w(f'conectar(n[{js_str(a)}], n[{js_str(b)}], "CommunicationPath", {js_str(t)});')
    w('exportar(d, "despliegue", false);')
    w('var d = diagrama(pArq, "Diagrama de paquetes por capas", "Package"); var cap = {};')
    capas = [("Capa específica de la aplicación", "subsystem", ["P1 Preparación de la teleconsulta", "P2 Exploración clínica remota", "P3 Asistencia inteligente", "P4 Gestión inteligente"]),
             ("Capa general de la aplicación", "subsystem", ["Autenticación y roles (CU01, CU26)", "Notificaciones (CU20)", "Auditoría (CU21)", "Teleconsulta WebRTC (CU14)"]),
             ("Capa intermedia", "middleware", ["FastAPI / SQLAlchemy", "Angular / Flutter", "MediaPipe / ML Kit", "ONNX / scikit-learn / YOLO"]),
             ("Capa de software del sistema", "system software", ["PostgreSQL (Neon)", "Linux (Render)", "Android / iOS", "Navegador web"])]
    for i, (capa, est, subs) in enumerate(capas):
        w(f'cap[{i}] = paquete(pArq, {js_str(capa)}); var pe = cap[{i}].Element; pe.Stereotype = {js_str(est)}; pe.Update(); poner(d, pe, 30, {30 + i * 170}, 900, 140);')
        for k, s in enumerate(subs):
            w(f'var sp = paquete(cap[{i}], {js_str(s)}); poner(d, sp.Element, {50 + k * 210}, {70 + i * 170}, 190, 80);')
    for i in range(3):
        w(f'conectar(cap[{i}].Element, cap[{i + 1}].Element, "Dependency", "", "use");')
    w('exportar(d, "paquetes", false);')

    w('r.CloseFile(); r.Exit(); WScript.Echo(exportados.join("\\n"));')
    cab = L[0]; resto = "\n".join(L[1:])
    i = resto.index('var pCU')
    cuerpo = "\n".join("LN=%d; %s" % (k, l) for k, l in enumerate(resto[i:].split("\n")))
    return cab + "\nvar LN=0;\n" + resto[:i] + "try {\n" + cuerpo + "\n} catch (e) { LOG.WriteLine('ERROR ' + e.message + ' en linea ' + LN); WScript.Echo('ERROR ' + e.message); r.CloseFile(); r.Exit(); }"



if __name__ == "__main__":
    os.makedirs(os.path.join(BOTTLE, "img"), exist_ok=True)
    codigo = generar()
    codigo = codigo.encode("ascii", "backslashreplace").decode("ascii")
    with open(os.path.join(BOTTLE, "sprint5.js"), "w", encoding="ascii") as f:
        f.write(codigo)
    print("Script escrito en", os.path.join(BOTTLE, "sprint5.js"))
