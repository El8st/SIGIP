import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from werkzeug.utils import secure_filename
from src.extensions import db
from src.models.proceso import Aspirante, EstudioAntecedentes

seguridad_bp = Blueprint("seguridad", __name__)


def verificar_rol_seguridad():
    claims = get_jwt()
    return claims.get("rol") in ("SEGURIDAD", "ADMIN")


@seguridad_bp.route("/pendientes", methods=["GET"])
@jwt_required()
def listar_pendientes():
    if not verificar_rol_seguridad():
        return jsonify({"error": "Acceso denegado"}), 403

    aspirantes = Aspirante.query.filter_by(estado="APLICA_TECNICAMENTE").order_by(Aspirante.id.desc()).all()
    pendientes = []
    for a in aspirantes:
        estudio = EstudioAntecedentes.query.filter_by(aspirante_id=a.id).first()
        if not estudio:
            pendientes.append({
                "id": a.id,
                "nombre_completo": a.nombre_completo,
                "documento": a.documento,
                "cargo_postulado": a.cargo_postulado,
                "area_solicitante": a.area_solicitante,
                "puntaje_total": float(a.puntaje_total or 0),
                "correo_jefe_area": a.correo_jefe_area,
                "estado": a.estado,
            })
    return jsonify(pendientes), 200


@seguridad_bp.route("/aprobados", methods=["GET"])
@jwt_required()
def listar_procesados():
    if not verificar_rol_seguridad():
        return jsonify({"error": "Acceso denegado"}), 403

    estudios = EstudioAntecedentes.query.order_by(EstudioAntecedentes.id.desc()).all()
    resultado = []
    for est in estudios:
        a = Aspirante.query.get(est.aspirante_id)
        if a:
            resultado.append({
                "id": a.id,
                "nombre_completo": a.nombre_completo,
                "documento": a.documento,
                "cargo_postulado": a.cargo_postulado,
                "estado": "Aprobado" if est.aprobado else "No aprobado",
                "estudio": {
                    "aprobado": bool(est.aprobado),
                    "observaciones": est.observaciones or "",
                    "correo_enviado_jefe": bool(est.correo_enviado_jefe),
                },
            })
    return jsonify(resultado), 200


@seguridad_bp.route("/aspirantes/<int:aspirante_id>/validar", methods=["POST"])
@jwt_required()
def validar_antecedentes(aspirante_id):
    if not verificar_rol_seguridad():
        return jsonify({"error": "Acceso denegado"}), 403

    aspirante = Aspirante.query.get_or_404(aspirante_id)
    usuario_id = int(get_jwt_identity())

    aprobado_raw = str(request.form.get("aprobado", "true")).lower()
    aprobado = aprobado_raw in ("true", "1", "si", "sí", "aprobado")
    observaciones = (request.form.get("observaciones") or "").strip()

    ruta_relativa = None
    archivo = request.files.get("evidencia")
    if archivo and archivo.filename:
        nombre_limpio = secure_filename(archivo.filename)
        nombre_unico = f"{aspirante.id}_{uuid.uuid4().hex[:8]}_{nombre_limpio}"
        carpeta_uploads = os.path.join(current_app.root_path, "uploads")
        os.makedirs(carpeta_uploads, exist_ok=True)
        ruta_fisica = os.path.join(carpeta_uploads, nombre_unico)
        archivo.save(ruta_fisica)
        ruta_relativa = os.path.join("uploads", nombre_unico)

    columnas_validas = {c.name for c in EstudioAntecedentes.__table__.columns}

    try:
        estudio = EstudioAntecedentes.query.filter_by(aspirante_id=aspirante.id).first()
        if not estudio:
            datos_estudio = {
                "aspirante_id": aspirante.id,
                "aprobado": aprobado,
                "observaciones": observaciones,
            }
            if "ruta_evidencia" in columnas_validas:
                datos_estudio["ruta_evidencia"] = ruta_relativa
            if "correo_enviado_jefe" in columnas_validas:
                datos_estudio["correo_enviado_jefe"] = False

            for col_usuario in ("validado_por", "evaluado_por", "analista_id", "usuario_id", "registrado_por"):
                if col_usuario in columnas_validas:
                    datos_estudio[col_usuario] = usuario_id

            estudio = EstudioAntecedentes(**datos_estudio)
            db.session.add(estudio)
        else:
            estudio.aprobado = aprobado
            estudio.observaciones = observaciones
            if ruta_relativa and "ruta_evidencia" in columnas_validas:
                estudio.ruta_evidencia = ruta_relativa

        aspirante.estado = "APLICA_TECNICAMENTE" if aprobado else "NO_APLICA"
        db.session.commit()

        return jsonify({
            "mensaje": "Estudio de seguridad registrado y devuelto a RR. HH. para consolidación.",
            "aprobado": aprobado,
            "estado": aspirante.estado,
        }), 200

        # Verificar valores permitidos en el ENUM de Aspirante.estado para no dejarlo vacío
        col_estado = Aspirante.__table__.columns.get("estado")
        valores_enum = getattr(col_estado.type, "enums", None) or []
        nuevo_estado = "APROBADO_SEGURIDAD" if aprobado else "RECHAZADO_SEGURIDAD"
        if valores_enum and nuevo_estado not in valores_enum:
            # Si el ENUM solo tiene los estados originales, mantener APLICA_TECNICAMENTE o NO_APLICA
            nuevo_estado = "APLICA_TECNICAMENTE" if aprobado else "NO_APLICA"

        aspirante.estado = nuevo_estado
        db.session.commit()

        return jsonify({
            "mensaje": "Estudio de seguridad registrado y devuelto a RR. HH. para consolidación.",
            "aprobado": aprobado,
            "estado": aspirante.estado,
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"No se pudo registrar la validación: {str(e)}"}), 400