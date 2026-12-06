import os
import smtplib
from email.message import EmailMessage


def enviar_notificacion_jefe(aspirante, estudio):
    """
    Envía el reporte consolidado al jefe de área tras aprobar antecedentes.
    Si no hay credenciales SMTP en .env, simula el envío en consola para desarrollo.
    """
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")

    asunto = f"[SIGIP] Candidato Apto para Decisión Final - {aspirante.nombre_completo} ({aspirante.cargo_postulado})"
    cuerpo = f"""Cordial saludo,

El sistema SIGIP informa que el siguiente aspirante ha superado exitosamente la evaluación técnica y la validación de antecedentes de seguridad:

- Nombre completo: {aspirante.nombre_completo}
- Documento: {aspirante.documento}
- Cargo postulado: {aspirante.cargo_postulado}
- Área solicitante: {aspirante.area_solicitante}
- Puntaje prueba técnica: {float(aspirante.puntaje_total or 0)} pts (APLICA)
- Estado de antecedentes: APROBADO
- Observaciones de seguridad: {estudio.observaciones or 'Sin novedades'}
- Archivo de evidencia: {estudio.ruta_evidencia}

Por favor proceda con su decisión final de contratación según el proceso interno.

Atentamente,
Sistema Integral de Gestión de Incorporación de Personal (SIGIP)
"""

    # Si no se han configurado credenciales SMTP, simulamos el envío sin error
    if not smtp_host or not smtp_user or not smtp_pass:
        print("\n" + "=" * 60)
        print("SIMULACIÓN DE CORREO ENVIADO AL JEFE DE ÁREA")
        print(f"Para: {aspirante.correo_jefe_area}")
        print(f"Asunto: {asunto}")
        print(cuerpo)
        print("=" * 60 + "\n")
        return True

    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = smtp_user
    msg["To"] = aspirante.correo_jefe_area
    msg.set_content(cuerpo)

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)

    return True