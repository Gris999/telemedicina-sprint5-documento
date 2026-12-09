"""Datos de casos de uso existentes y modelo de datos."""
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

