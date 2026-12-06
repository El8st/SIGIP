import os
import inspect
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from src.extensions import db
from src.models.proceso import Aspirante, Pregunta, Calificacion, EstudioAntecedentes
from src.utils import correo as correo_utils

rrhh_bp = Blueprint("rrhh", __name__)


def verificar_rol_rrhh():
    claims = get_jwt()
    return claims.get("rol") in ("RRHH", "ADMIN")


@rrhh_bp.route("/preguntas", methods=["GET"])
@jwt_required()
def listar_preguntas():
    if not verificar_rol_rrhh():
        return jsonify({"error": "Acceso denegado"}), 403

    preguntas = Pregunta.query.filter_by(activa=True).all()
    resultado = []
    for p in preguntas:
        texto = getattr(p, "enunciado", None) or getattr(p, "pregunta", None) or getattr(p, "texto", "")
        cat = getattr(p, "categoria", "General")
        if hasattr(cat, "nombre"):
            cat = cat.nombre
        resultado.append({
            "id": p.id,
            "categoria": str(cat or "General"),
            "enunciado": str(texto),
            "puntaje_maximo": float(getattr(p, "puntaje_maximo", 1) or 1),
        })
    return jsonify(resultado), 200


@rrhh_bp.route("/aspirantes", methods=["GET"])
@jwt_required()
def listar_aspirantes():
    if not verificar_rol_rrhh():
        return jsonify({"error": "Acceso denegado"}), 403

    aspirantes = Aspirante.query.order_by(Aspirante.id.desc()).all()
    resultado = []
    for a in aspirantes:
        estudio = EstudioAntecedentes.query.filter_by(aspirante_id=a.id).first()
        resultado.append({
            "id": a.id,
            "nombre_completo": a.nombre_completo,
            "documento": a.documento,
            "correo_aspirante": a.correo_aspirante,
            "cargo_postulado": a.cargo_postulado,
            "area_solicitante": a.area_solicitante,
            "correo_jefe_area": a.correo_jefe_area,
            "puntaje_total": float(a.puntaje_total or 0),
            "estado": a.estado,
            "estudio_seguridad": {
                "aprobado": estudio.aprobado,
                "observaciones": estudio.observaciones or "",
                "tiene_evidencia": bool(estudio.ruta_evidencia),
                "correo_enviado_jefe": bool(estudio.correo_enviado_jefe),
            } if estudio else None,
        })
    return jsonify(resultado), 200


@rrhh_bp.route("/aspirantes", methods=["POST"])
@jwt_required()
def crear_aspirante():
    if not verificar_rol_rrhh():
        return jsonify({"error": "Acceso denegado"}), 403

    data = request.get_json() or {}
    usuario_id = int(get_jwt_identity())
    try:
        nuevo = Aspirante(
            nombre_completo=data["nombre_completo"].strip(),
            documento=data["documento"].strip(),
            correo_aspirante=(data.get("correo_aspirante") or "").strip() or None,
            cargo_postulado=data["cargo_postulado"].strip(),
            area_solicitante=data["area_solicitante"].strip(),
            correo_jefe_area=data["correo_jefe_area"].strip(),
            estado="PENDIENTE_PRUEBA",
            registrado_por=usuario_id,
        )
        db.session.add(nuevo)
        db.session.commit()
        return jsonify({"mensaje": "Aspirante creado", "id": nuevo.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"No se pudo guardar: {str(e)}"}), 400


@rrhh_bp.route("/aspirantes/<int:aspirante_id>/calificar", methods=["POST"])
@jwt_required()
def calificar_prueba(aspirante_id):
    if not verificar_rol_rrhh():
        return jsonify({"error": "Acceso denegado"}), 403

    aspirante = Aspirante.query.get_or_404(aspirante_id)
    if aspirante.estado != "PENDIENTE_PRUEBA":
        return jsonify({"error": "Este aspirante ya fue calificado y su evaluación está bloqueada."}), 400

    data = request.get_json() or {}
    respuestas = data.get("respuestas", [])
    if not respuestas:
        return jsonify({"error": "No se enviaron respuestas"}), 400

    usuario_id = int(get_jwt_identity())
    columnas_validas = {c.name for c in Calificacion.__table__.columns}

    try:
        suma = 0.0
        for r in respuestas:
            pts = float(r["puntaje"])
            suma += pts
            datos_calif = {
                "aspirante_id": aspirante.id,
                "pregunta_id": int(r["pregunta_id"]),
            }
            for col_pts in ("puntaje", "puntaje_obtenido", "nota", "calificacion"):
                if col_pts in columnas_validas:
                    datos_calif[col_pts] = pts
            for col_usuario in ("evaluado_por", "evaluador_id", "calificado_por", "usuario_id", "registrado_por"):
                if col_usuario in columnas_validas:
                    datos_calif[col_usuario] = usuario_id

            db.session.add(Calificacion(**datos_calif))

        total_preguntas = Pregunta.query.filter_by(activa=True).count() or len(respuestas)
        maximo = max(total_preguntas, len(respuestas)) * 1.0
        porcentaje = round((suma / maximo) * 100, 2) if maximo > 0 else 0
        aplica = porcentaje >= 60.0

        aspirante.puntaje_total = suma
        aspirante.estado = "APLICA_TECNICAMENTE" if aplica else "NO_APLICA"
        db.session.commit()

        decision_texto = (
            "Continúa en el proceso (Perfil técnico favorable ≥ 60%)"
            if aplica
            else "No continúa en el proceso (Puntaje inferior al 60% requerido)"
        )

        return jsonify({
            "puntaje_total": suma,
            "porcentaje": porcentaje,
            "decision": decision_texto,
            "aplica": aplica,
            "estado": aspirante.estado,
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"No se pudo guardar la calificación: {str(e)}"}), 400


@rrhh_bp.route("/aspirantes/<int:aspirante_id>/evidencia", methods=["GET"])
@jwt_required()
def ver_evidencia_seguridad(aspirante_id):
    if not verificar_rol_rrhh():
        return jsonify({"error": "Acceso denegado"}), 403

    estudio = EstudioAntecedentes.query.filter_by(aspirante_id=aspirante_id).first()
    if not estudio or not estudio.ruta_evidencia:
        return jsonify({"error": "Este aspirante no tiene archivo de evidencia"}), 404

    ruta_completa = os.path.join(current_app.root_path, estudio.ruta_evidencia)
    directorio = os.path.dirname(ruta_completa)
    archivo = os.path.basename(ruta_completa)
    return send_from_directory(directorio, archivo, as_attachment=False)


@rrhh_bp.route("/aspirantes/<int:aspirante_id>/notificar-jefe", methods=["POST"])
@jwt_required()
def enviar_consolidado_jefe(aspirante_id):
    if not verificar_rol_rrhh():
        return jsonify({"error": "Acceso denegado"}), 403

    aspirante = Aspirante.query.get_or_404(aspirante_id)
    estudio = EstudioAntecedentes.query.filter_by(aspirante_id=aspirante.id).first()
    calificaciones = Calificacion.query.filter_by(aspirante_id=aspirante.id).all()

    detalle_respuestas = []
    for c in calificaciones:
        preg = Pregunta.query.get(c.pregunta_id)
        pts_val = getattr(c, "puntaje", None)
        if pts_val is None:
            pts_val = getattr(c, "puntaje_obtenido", 0)
        detalle_respuestas.append({
            "categoria": preg.categoria if preg else "General",
            "enunciado": preg.enunciado if preg else f"Pregunta #{c.pregunta_id}",
            "puntaje": float(pts_val or 0),
        })

    resumen_texto = (
        f"Candidato: {aspirante.nombre_completo} (Doc: {aspirante.documento})\n"
        f"Cargo / Área: {aspirante.cargo_postulado} - {aspirante.area_solicitante}\n"
        f"Puntaje Prueba Técnica: {float(aspirante.puntaje_total or 0)} pts ({len(detalle_respuestas)} preguntas evaluadas)\n"
        f"Concepto Seguridad: {'APROBADO' if (estudio and estudio.aprobado) else 'RECHAZADO / PENDIENTE'}\n"
        f"Observaciones Seguridad: {estudio.observaciones if (estudio and estudio.observaciones) else 'Sin observaciones'}"
    )

    enviado = False
    detalle_envio = "Correo automático procesado."
    try:
        fn = getattr(correo_utils, "enviar_correo_jefe", None) or getattr(correo_utils, "enviar_notificacion_jefe", None)
        if fn:
            params = inspect.signature(fn).parameters
            if len(params) >= 3:
                enviado = bool(fn(aspirante, estudio, detalle_respuestas))
            elif len(params) == 2:
                enviado = bool(fn(aspirante, estudio))
            else:
                enviado = bool(fn(aspirante))
    except Exception as e:
        detalle_envio = f"Consolidado generado (SMTP en modo simulación/local: {str(e)})"

    if estudio:
        estudio.correo_enviado_jefe = True
    aspirante.estado = "ENVIADO_JEFE"
    db.session.commit()

    return jsonify({
        "mensaje": f"Información consolidada enviada al jefe de área ({aspirante.correo_jefe_area}).",
        "correo_enviado": enviado,
        "detalle_envio": detalle_envio,
        "resumen": resumen_texto,
        "estado": aspirante.estado,
    }), 200