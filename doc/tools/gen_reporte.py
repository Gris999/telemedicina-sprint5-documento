"""Genera capitulos/gen/reporte_pruebas.tex (formato del Reporte de Prueba del ejemplo)."""
RESP = "Sandoval Sanchez Gustavo Antonio"
CU = [
 ("CU37", "Gestionar consentimientos informados", "133, HU5-134",
  "El paciente lee y firma el consentimiento con trazo manuscrito y confirmación biométrica; el sistema sella la firma con SHA-256 y bloquea la teleconsulta sin consentimiento vigente.",
  ["El administrador publicó la plantilla vigente.", "El paciente tiene sesión iniciada en la app móvil."],
  [("Publica una nueva versión de la plantilla", "Guarda la versión 1 y la marca vigente", "La plantilla queda disponible"),
   ("Abre el consentimiento en el móvil", "Muestra el texto completo y el recuadro de firma", "El paciente lee antes de firmar"),
   ("Firma sin confirmación biométrica", "Responde 422", "No se registra la firma"),
   ("Firma con trazo y biometría", "Responde 201 con sello SHA-256 de 64 caracteres", "Consentimiento VIGENTE"),
   ("Firma por segunda vez", "Responde 409", "No se duplica"),
   ("Revoca el consentimiento", "Estado REVOCADO y auditoría", "El historial muestra REVOCADO"),
   ("Publica una versión nueva", "Los consentimientos previos pasan a REEMPLAZADO", "El paciente debe firmar otra vez")],
  "La firma, el sellado, la revocación y el control de versiones funcionan en web y móvil.",
  [("web_cu37", "Web: publicación de la plantilla"), ("mov_cu37", "Móvil: lectura y firma"), ("mov_cu37b", "Móvil: historial de consentimientos")]),
 ("CU38", "Realizar prueba de dispositivos y sala de espera virtual", "135, HU5-136",
  "Antes de la teleconsulta el paciente prueba cámara, micrófono y red, y espera en la sala virtual hasta que el médico lo admite.",
  ["El paciente tiene una cita en la entidad.", "El paciente tiene consentimiento vigente (CU37)."],
  [("Ingresa a la sala sin consentimiento", "Responde 403 con el motivo", "Se indica firmar el consentimiento"),
   ("Ingresa con el micrófono bloqueado", "Responde 422 con el resultado por dispositivo", "Muestra micrófono ERROR"),
   ("Ingresa con dispositivos correctos", "Responde 201 y estado EN\\_ESPERA", "El paciente queda en la sala"),
   ("El médico abre el panel", "Lista paciente, hora y resultado de la prueba", "Ve a Ana Rojas 08:00"),
   ("El médico pulsa Admitir", "Estado ADMITIDO y sala de videollamada", "Se abre la consulta virtual"),
   ("Un paciente intenta ver el panel", "Responde 403", "Acceso denegado")],
  "La prueba de dispositivos, el bloqueo sin consentimiento y la admisión funcionan.",
  [("web_cu38", "Web: panel de sala de espera del médico"), ("mov_cu38b", "Móvil: bloqueo sin consentimiento"), ("mov_cu38", "Móvil: resultado de la prueba de dispositivos")]),
 ("CU39", "Verificar identidad del paciente", "137, HU5-138",
  "El paciente fotografía su carnet y se toma una selfie con prueba de vida; el teléfono calcula los vectores faciales y el servidor compara su similitud.",
  ["El paciente tiene perfil en la entidad.", "La app tiene permiso de cámara."],
  [("Fotografía el carnet", "Detecta un rostro y calcula su vector", "Habilita la selfie"),
   ("Selfie sin parpadear", "Rechaza la prueba de vida", "Pide parpadear o sonreír"),
   ("Envía vectores distintos tres veces", "Similitud baja; al tercer intento EN\\_REVISION", "Pasa a revisión manual"),
   ("Recepción abre la revisión", "Lista paciente, similitud e intentos", "Ve el caso pendiente"),
   ("Recepción aprueba", "Estado VERIFICADO y auditoría", "La identidad queda verificada")],
  "El flujo de verificación y la revisión manual funcionan; las imágenes no salen del teléfono.",
  [("mov_cu39", "Móvil: pasos de verificación"), ("web_cu39", "Web: revisión manual en recepción")]),
 ("CU40", "Medir signos vitales por cámara (rPPG)", "139, HU5-140",
  "Durante la teleconsulta el médico mide la frecuencia cardiaca y respiratoria del paciente a partir del video (algoritmo POS y FFT).",
  ["Teleconsulta en curso.", "Rostro del paciente visible con buena luz."],
  [("Pulsa Medir signos", "Muestra la cuenta regresiva de 20 s", "Se capturan muestras RGB de la frente"),
   ("Termina la medición", "El servidor aplica POS, filtro y FFT", "FC 72 lpm, calidad 0,98"),
   ("Señal de baja calidad", "registrado = false", "Pide mejorar la luz y repetir"),
   ("Menos de 10 s de muestras", "Responde 422", "No se registra")],
  "La medición recupera 72 lpm de una señal de 1,2 Hz; las de baja calidad no se registran.",
  [("web_cu40_41", "Web: medición rPPG y anotación")]),
 ("CU41", "Anotar capturas durante la teleconsulta", "141, HU5-142",
  "El médico dibuja sobre el video del paciente, guarda la captura anotada y la asocia a la consulta.",
  ["Teleconsulta en curso."],
  [("Dibuja sobre el video", "Muestra el trazo en rojo", "Se marca la zona"),
   ("Pulsa Capturar y guardar", "Responde 201", "La captura queda en la consulta"),
   ("Un paciente intenta guardar", "Responde 403", "Acceso denegado")],
  "Las capturas anotadas se guardan asociadas a la cita.",
  [("web_cu40_41", "Web: anotación sobre el video")]),
 ("CU42", "Medir movilidad articular", "143, HU5-144",
  "El paciente realiza el movimiento ante la cámara; el teléfono detecta la pose y calcula el ángulo máximo de la articulación.",
  ["El paciente tiene sesión iniciada en la app."],
  [("Elige HOMBRO y selecciona fotogramas", "Calcula el ángulo en cada fotograma", "Obtiene la serie de ángulos"),
   ("Envía una serie con un pico de ruido", "Usa el percentil 95", "Descarta el pico (135° en lugar de 199°)"),
   ("El médico consulta la evolución", "Lista fecha, articulación y ángulo", "Ve 135° y 150°")],
  "La medición y la evolución se registran y se muestran correctamente.",
  [("mov_cu42", "Móvil: medición de movilidad"), ("web_cu42_44", "Web: evolución del paciente")]),
 ("CU43", "Gestionar consulta asíncrona priorizada", "145, HU5-146",
  "El paciente envía su problema con fotos; el sistema asigna prioridad y plazo, y el médico responde desde una bandeja ordenada.",
  ["El paciente tiene sesión iniciada."],
  [("Envía «herida con pus, fiebre y sangrado»", "Prioridad ALTA, plazo 4 h", "Encabeza la bandeja"),
   ("Envía «herida que supura y está hinchada»", "Prioridad MEDIA, plazo 24 h", "Aviso con el plazo"),
   ("Envía «control de una cicatriz leve»", "Prioridad BAJA, plazo 72 h", "Queda al final"),
   ("El médico responde", "Estado RESPONDIDA", "Sale de la bandeja pendiente")],
  "La priorización ordena la bandeja y el paciente recibe la respuesta.",
  [("mov_cu43", "Móvil: envío y seguimiento"), ("web_cu43", "Web: bandeja priorizada del médico")]),
 ("CU44", "Analizar la tos del paciente", "147, HU5-148",
  "El paciente graba 5 segundos de tos; el servidor cuenta los episodios y la clasifica como seca o productiva.",
  ["Permiso de micrófono concedido."],
  [("Graba solo silencio", "Clase SIN\\_TOS", "Pide grabar de nuevo"),
   ("Graba tres episodios de tos", "Detecta 3 episodios, clase SECA", "Muestra el resultado y el aviso"),
   ("El médico consulta el historial", "Lista clase, confianza y episodios", "Ve el análisis")],
  "El conteo de episodios y la clasificación funcionan; el resultado se presenta como orientativo.",
  [("mov_cu44", "Móvil: grabación de tos"), ("web_cu42_44", "Web: historial de análisis")]),
 ("CU45", "Verificar la toma de medicamentos", "149, HU5-150",
  "El paciente muestra la pastilla a la cámara; el teléfono la reconoce y el sistema confirma que coincide con su tratamiento.",
  ["El paciente tiene un tratamiento activo."],
  [("Muestra paracetamol (confianza 0,91)", "Tipo VERIFICADA", "Toma registrada"),
   ("Muestra ibuprofeno", "Tipo ALERTA", "Avisa que no coincide"),
   ("Reconocimiento con confianza 0,2", "Responde 422", "Pide acercar o registrar manualmente"),
   ("Registra manualmente", "Tipo MANUAL", "Toma registrada")],
  "Las tomas verificadas, las alertas y el registro manual funcionan.",
  [("mov_cu45", "Móvil: confirmación de toma")]),
 ("CU46", "Predecir riesgo de inasistencia", "151, HU5-152",
  "El sistema calcula la probabilidad de inasistencia de las citas del día siguiente y el personal envía un recordatorio o libera el cupo.",
  ["Existen citas programadas para mañana."],
  [("Pulsa Calcular", "Calcula la probabilidad de cada cita", "Lista ordenada de mayor a menor riesgo"),
   ("Revisa la cita \\#3", "84 \\%, nivel ALTO", "Sin confirmar, temprano y con 46 días de anticipación"),
   ("Pulsa Recordatorio", "Acción RECORDATORIO y auditoría", "Queda registrada"),
   ("Libera una cita confirmada", "Responde 409", "No se libera")],
  "El modelo ordena las citas por riesgo y las acciones quedan auditadas.",
  [("web_cu46", "Web: panel de riesgo de inasistencia")]),
 ("CU47", "Realizar vigilancia epidemiológica", "153, HU5-154",
  "El sistema compara los casos de cada código CIE-10 de la semana con el umbral de las semanas anteriores y genera alertas de brote.",
  ["La HCE registra diagnósticos con código CIE-10."],
  [("Pulsa Analizar semana actual", "Calcula media + 2 desviaciones de 8 semanas", "Umbral por código"),
   ("A09 con 14 casos (umbral 3)", "Genera alerta ACTIVA", "Aparece en la lista"),
   ("J06 con 5 casos (umbral 4)", "Genera alerta ACTIVA", "Aparece en la lista"),
   ("Pulsa Marcar atendida", "Estado ATENDIDA y auditoría", "La alerta se cierra")],
  "Las alertas de brote se generan y se atienden correctamente.",
  [("web_cu47", "Web: alertas epidemiológicas")]),
 ("CU48", "Intercambiar información clínica en HL7 FHIR", "155, HU5-156",
  "El médico exporta la información del paciente como Bundle FHIR R4 validado e importa Bundles de otras instituciones.",
  ["El paciente tiene consentimiento vigente para compartir datos (CU37)."],
  [("Exporta sin consentimiento de datos", "Responde 403", "No se exporta"),
   ("Exporta con consentimiento", "Bundle con Patient y Observation (LOINC 8867-4)", "3 recursos validados"),
   ("Exporta un paciente de otra entidad", "Responde 404", "Aislamiento por entidad"),
   ("Importa un Bundle inválido", "Responde 422 con los errores", "No se importa"),
   ("Importa un Bundle válido", "Registra el intercambio y la auditoría", "1 Patient importado")],
  "La exportación e importación FHIR validan el contenido y respetan el consentimiento.",
  [("web_cu48", "Web: exportación del Bundle FHIR")]),
]

def tabla_cu(cu, nombre, hu, desc, pre):
    pre_t = " \\newline ".join(f"{i}) {p}" for i, p in enumerate(pre, 1))
    return (f"\\noindent\\textbf{{Nombre de Caso de Uso: {cu}. {nombre}}}\\par\\smallskip\n"
            "\\noindent\\begin{tabularx}{\\linewidth}{|p{4.2cm}|X|}\\hline\n"
            f"\\textbf{{Caso de uso}} & {cu} -- {nombre} (HU5-{hu}) \\\\ \\hline\n"
            f"\\textbf{{Descripción}} & {desc} \\\\ \\hline\n"
            f"\\textbf{{Precondiciones}} & {pre_t} \\\\ \\hline\n\\end{{tabularx}}\\par\\medskip\n")

def tabla_pasos(pasos):
    s = ("\\begin{longtable}{|p{0.9cm}|p{3.4cm}|p{3.6cm}|p{3.6cm}|p{1.7cm}|}\\hline\n"
         "\\textbf{Paso} & \\textbf{Acción del usuario} & \\textbf{Respuesta del sistema} & \\textbf{Resultado esperado} & \\textbf{Estado} \\\\ \\hline\\endhead\n")
    for i, (a, r, e) in enumerate(pasos, 1):
        s += f"{i} & {a} & {r} & {e} & Aprobado \\\\ \\hline\n"
    return s + "\\end{longtable}\n"

def tabla_cierre(res, imgs):
    figs = "".join(
        f"\\begin{{minipage}}[t]{{{'0.95' if i.startswith('web') else '0.42'}\\linewidth}}\\centering\n"
        f"\\includegraphics[width=\\linewidth,height=8cm,keepaspectratio]{{img/s5/{i}}}\\par\\footnotesize {c}\\end{{minipage}}\\par\\smallskip\n"
        for i, c in imgs)
    return ("\\noindent\\begin{tabularx}{\\linewidth}{|p{2.6cm}|X|}\\hline\n"
            f"\\textbf{{Responsable}} & {RESP} \\\\ \\hline\n"
            f"\\textbf{{Resultado de la prueba}} & La prueba fue exitosa. {res} \\\\ \\hline\n"
            "\\textbf{Adjunto} & \\\\ \\hline\n\\end{tabularx}\\par\\smallskip\n"
            f"\\begin{{center}}\n{figs}\\end{{center}}\n\\clearpage\n")

out = ["% Generado por tools/gen_reporte.py\n"]
for cu, nombre, hu, desc, pre, pasos, res, imgs in CU:
    out += [tabla_cu(cu, nombre, hu, desc, pre), tabla_pasos(pasos), tabla_cierre(res, imgs)]
open("capitulos/gen/reporte_pruebas.tex", "w").write("".join(out))
print("ok", len(CU))
