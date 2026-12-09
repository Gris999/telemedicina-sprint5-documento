"""Datos estructurados del Sprint 5: una sola fuente para tablas del documento.

Se usa desde gen_tablas.py para generar los .tex de capitulos/gen/.
"""

# (num, nombre, paquete, actores, plataforma, descripción)
CASOS_USO = [
    (37, "Gestionar consentimientos informados", "P1",
     "Paciente, Médico, Administrador", "Móvil / Web",
     "Permite al paciente leer, firmar con trazo manuscrito y confirmar con la biometría del dispositivo el consentimiento informado de teleconsulta y de tratamiento de datos. Guarda la versión aceptada, la fecha, el dispositivo y un sello SHA-256; permite revocarlo y bloquea el ingreso a la teleconsulta (CU14) si no existe un consentimiento vigente."),
    (38, "Ingresar a sala de espera virtual y probar dispositivos", "P1",
     "Paciente, Médico", "Web / Móvil",
     "Antes de la teleconsulta verifica cámara, micrófono y calidad de la conexión del paciente, lo ubica en una sala de espera virtual en tiempo real y permite al médico admitirlo a la videollamada."),
    (39, "Verificar identidad del paciente con biometría", "P1",
     "Paciente, Recepción", "Móvil",
     "Compara una selfie con la fotografía del documento de identidad mediante reconocimiento facial, con prueba de vida (parpadeo o giro), y registra el resultado de la verificación en el perfil del paciente."),
    (40, "Medir signos vitales con la cámara", "P2",
     "Médico, Paciente", "Web / Móvil",
     "Durante la teleconsulta estima la frecuencia cardiaca y respiratoria del paciente a partir del video de su rostro mediante fotopletismografía remota (rPPG) y registra la medición en la consulta."),
    (41, "Anotar sobre el video de la teleconsulta", "P2",
     "Médico, Paciente", "Web / Móvil",
     "Permite al médico congelar un fotograma y dibujar o señalar sobre el video del paciente en tiempo real mediante el canal de datos de WebRTC, guardando la captura anotada como evidencia en la ficha médica (CU09)."),
    (42, "Medir la movilidad articular por visión computacional", "P2",
     "Médico, Paciente", "Web / Móvil",
     "Detecta los puntos del cuerpo mediante estimación de pose y calcula los ángulos de movilidad de hombro, codo, rodilla, cadera o cuello, registrando la medición y su evolución en la HCE (CU28)."),
    (43, "Gestionar teleconsulta asíncrona con priorización por IA", "P3",
     "Paciente, Médico", "Móvil / Web",
     "Permite al paciente enviar fotografías y una descripción de su problema sin videollamada. Un modelo de clasificación de lesiones de piel asigna una prioridad orientativa y el médico responde dentro de un plazo máximo definido."),
    (44, "Analizar la tos por audio", "P3",
     "Paciente, Médico", "Móvil / Web",
     "Graba la tos del paciente, extrae sus características acústicas (MFCC) y un clasificador entrenado con datos públicos estima si el patrón es preocupante, dejando el resultado como apoyo para el médico."),
    (45, "Verificar la toma de medicamentos con la cámara", "P3",
     "Paciente, Médico", "Móvil",
     "Reconoce el medicamento mostrado a la cámara mediante un modelo de detección de objetos, lo compara con el tratamiento vigente (CU17) y registra la dosis como tomada o alerta si no coincide."),
    (46, "Predecir inasistencias y reasignar turnos", "P4",
     "Administrador, Recepción, Paciente", "Web",
     "Calcula el riesgo de inasistencia de cada cita según el historial, la anticipación, el horario y la confirmación del paciente; refuerza el recordatorio (CU20) y ofrece el turno a la lista de espera (CU07) si el paciente no confirma."),
    (47, "Gestionar vigilancia epidemiológica", "P4",
     "Administrador, Médico", "Web",
     "Agrupa los diagnósticos CIE por semana, detecta aumentos por encima del comportamiento esperado y genera alertas y un panel de casos para la entidad de salud."),
    (48, "Intercambiar historias clínicas con HL7 FHIR", "P4",
     "Médico, Administrador", "Web",
     "Exporta e importa la información clínica del paciente (Patient, Encounter, Condition, Observation, MedicationRequest) en el estándar HL7 FHIR R4, respetando el aislamiento por entidad y el consentimiento del paciente."),
]

PAQUETES = {
    "P1": "Preparación de la teleconsulta",
    "P2": "Exploración clínica remota",
    "P3": "Asistencia inteligente al médico",
    "P4": "Gestión inteligente de la entidad",
}

# Requisitos funcionales (continúan desde RF-25 del documento grupal)
RF = [
    ("Consentimiento informado digital", "El sistema debe permitir al paciente firmar, consultar y revocar consentimientos informados versionados, y debe impedir el ingreso a una teleconsulta sin un consentimiento vigente.", "Móvil / Web", "Alta"),
    ("Sala de espera y prueba de dispositivos", "El sistema debe verificar cámara, micrófono y conexión del paciente antes de la teleconsulta y mantenerlo en una sala de espera hasta que el médico lo admita.", "Web / Móvil", "Alta"),
    ("Verificación biométrica de identidad", "El sistema debe comparar la selfie del paciente con su documento de identidad, con prueba de vida, y registrar el resultado de la verificación.", "Móvil", "Alta"),
    ("Medición de signos vitales por cámara", "El sistema debe estimar la frecuencia cardiaca y respiratoria del paciente a partir del video y registrar la medición en la consulta.", "Web / Móvil", "Media"),
    ("Anotación sobre el video", "El sistema debe permitir al médico dibujar y señalar sobre el video de la teleconsulta y guardar la captura anotada en la ficha médica.", "Web / Móvil", "Media"),
    ("Medición de movilidad articular", "El sistema debe calcular ángulos articulares mediante estimación de pose y registrar su evolución en la HCE.", "Web / Móvil", "Media"),
    ("Teleconsulta asíncrona priorizada", "El sistema debe recibir consultas con fotografías, asignarles una prioridad orientativa mediante IA y controlar el plazo máximo de respuesta del médico.", "Móvil / Web", "Alta"),
    ("Análisis de tos por audio", "El sistema debe grabar la tos del paciente, clasificarla mediante un modelo entrenado y presentar el resultado como apoyo al médico.", "Móvil / Web", "Media"),
    ("Verificación de medicamentos", "El sistema debe reconocer el medicamento mostrado a la cámara, compararlo con el tratamiento vigente y registrar la toma o generar una alerta.", "Móvil", "Media"),
    ("Predicción de inasistencias", "El sistema debe calcular el riesgo de inasistencia de cada cita, reforzar el recordatorio y reasignar el turno a la lista de espera cuando el paciente no confirme.", "Web", "Alta"),
    ("Vigilancia epidemiológica", "El sistema debe detectar aumentos inusuales de diagnósticos CIE por semana y alertar al administrador de la entidad.", "Web", "Media"),
    ("Interoperabilidad HL7 FHIR", "El sistema debe exportar e importar la historia clínica del paciente en formato HL7 FHIR R4.", "Web", "Media"),
]

# Requisitos no funcionales (continúan desde RNF-16)
RNF = [
    ("Privacidad de datos biométricos", "Las imágenes faciales y del documento deben procesarse solo para la verificación, guardarse cifradas y eliminarse tras el plazo de retención; la huella del dispositivo nunca sale del teléfono.", "Móvil", "Alta"),
    ("Integridad del consentimiento", "Cada consentimiento debe conservar un sello SHA-256 de su contenido y firma que permita detectar cualquier alteración posterior.", "Web / Móvil", "Alta"),
    ("Carácter orientativo de la IA", "Todo resultado de un modelo de IA debe mostrarse como apoyo a la decisión clínica, indicando su nivel de confianza, y nunca como diagnóstico.", "Web / Móvil", "Alta"),
    ("Precisión mínima de mediciones", "La frecuencia cardiaca por cámara debe tener un error medio inferior a 5 lpm y los ángulos articulares inferior a 5 grados frente a un instrumento de referencia, en buenas condiciones de luz.", "Web / Móvil", "Media"),
    ("Procesamiento en el dispositivo", "La estimación de pose y la detección de prueba de vida deben ejecutarse en el dispositivo del paciente para reducir la latencia y no enviar video continuo al servidor.", "Móvil", "Media"),
    ("Conformidad con HL7 FHIR R4", "Los recursos exportados deben validar contra el esquema oficial de HL7 FHIR R4.", "Web", "Media"),
]

# Product Backlog del Sprint 5 (continúa desde I-132).
# (rol, descripción, prioridad, horas, plataforma)
BACKLOG = [
    ("Product Owner", "Planificación del Sprint 5 y selección de los casos de uso CU37 al CU48", "Alta", 2, "N/A"),
    ("Scrum Master", "Investigación de sistemas similares y repositorios de código abierto (rPPG, tos, pose, FHIR)", "Alta", 3, "N/A"),
    ("Developers", "Especificación SDD (OpenSpec) y contratos de API de los doce casos de uso", "Alta", 6, "N/A"),
    ("Developers", "Modelado UML 2.5 en Enterprise Architect (casos de uso, secuencia, estado, tiempo, clases)", "Alta", 8, "N/A"),
    ("Developers", "Modelado de arquitectura C4 (niveles 1 al 4) y despliegue", "Alta", 3, "N/A"),
    ("Developers", "Diseño de datos: nuevas tablas y migraciones Alembic", "Alta", 3, "N/A"),
]

# Tareas por caso de uso: (CU, [(capa, detalle, horas)])
TAREAS_CU = {
    37: [("Backend", "Modelo de consentimientos versionados, firma, sello SHA-256, revocación y bloqueo de CU14", 3),
         ("Frontend Móvil", "Lectura del documento, firma manuscrita y confirmación con biometría del dispositivo", 3),
         ("Frontend Web", "Consulta del estado de consentimientos del paciente para médico y administrador", 1)],
    38: [("Backend", "Estado de sala de espera en tiempo real (WebSocket) y admisión por el médico", 2),
         ("Frontend Móvil", "Prueba de cámara, micrófono y red; vista de espera", 2),
         ("Frontend Web", "Panel de pacientes en espera y acción de admitir", 2)],
    39: [("Backend", "Comparación facial con DeepFace y registro de verificaciones", 3),
         ("Frontend Móvil", "Captura de documento y selfie con prueba de vida (ML Kit)", 3)],
    40: [("Backend", "Algoritmo rPPG (POS) sobre señal de color y registro de signos vitales", 4),
         ("Frontend Web", "Captura de la región del rostro y visualización de la medición", 2)],
    41: [("Frontend Web", "Lienzo de anotaciones sobre el video y envío por DataChannel", 3),
         ("Frontend Móvil", "Recepción y dibujo de anotaciones del médico", 2),
         ("Backend", "Almacenamiento de capturas anotadas en la ficha (CU09)", 1)],
    42: [("Frontend Móvil", "Estimación de pose con ML Kit y cálculo de ángulos", 3),
         ("Frontend Web", "Estimación de pose con MediaPipe y gráfico de evolución", 2),
         ("Backend", "Registro de mediciones articulares en la HCE (CU28)", 1)],
    43: [("Backend", "Consultas asíncronas, plazo de respuesta y clasificación ONNX de lesiones", 4),
         ("Frontend Móvil", "Envío de fotografías y seguimiento de la respuesta", 2),
         ("Frontend Web", "Bandeja priorizada y respuesta del médico", 2)],
    44: [("Backend", "Extracción MFCC, entrenamiento con COUGHVID y endpoint de clasificación", 4),
         ("Frontend Móvil", "Grabación guiada de la tos y visualización del resultado", 2)],
    45: [("Backend", "Entrenamiento YOLO, inferencia y registro de toma en el tratamiento (CU17)", 4),
         ("Frontend Móvil", "Captura del medicamento y confirmación o alerta", 2)],
    46: [("Backend", "Modelo de riesgo (regresión logística), tarea programada y reasignación (CU07, CU20)", 4),
         ("Frontend Web", "Panel de citas con riesgo y acciones de recepción", 2)],
    47: [("Backend", "Agregación semanal de diagnósticos CIE y detección de brotes", 3),
         ("Frontend Web", "Panel epidemiológico con alertas y gráfico de tendencia", 2)],
    48: [("Backend", "Mapeo a recursos FHIR R4, exportación e importación validada", 4),
         ("Frontend Web", "Acciones de exportar e importar historia clínica", 1)],
}

CIERRE = [
    ("Developers", "Pruebas automatizadas (pytest, Vitest, flutter test) y reporte de pruebas", "Alta", 4, "Web / Móvil"),
    ("Scrum Master", "Sprint Review, Sprint Retrospective y actualización de artefactos", "Media", 2, "N/A"),
    ("Product Owner", "Documentación final del Sprint 5", "Alta", 3, "N/A"),
]

PLATAFORMA_CAPA = {"Backend": "Web / Móvil", "Frontend Web": "Web", "Frontend Móvil": "Móvil"}
PRIMER_ID = 133
