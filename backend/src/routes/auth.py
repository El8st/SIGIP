from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt
from src.extensions import db
from src.models import Usuario, Rol

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/seed", methods=["POST"])
def seed_usuarios():
    """Crea los 4 usuarios base del sistema si aún no existen."""
    roles = {r.nombre: r.id for r in Rol.query.all()}
    if not roles:
        return jsonify({"error": "No se encontraron roles en la base de datos"}), 400

    usuarios_iniciales = [
        ("Administrador SIGIP", "admin@sigip.com", "Admin123*", "ADMIN"),
        ("Analista RRHH 1", "rrhh1@sigip.com", "Rrhh123*", "RRHH"),
        ("Analista RRHH 2", "rrhh2@sigip.com", "Rrhh123*", "RRHH"),
        ("Oficial de Seguridad", "seguridad@sigip.com", "Seguridad123*", "SEGURIDAD"),
    ]

    creados = []
    for nombre, correo, password, rol_nombre in usuarios_iniciales:
        if not Usuario.query.filter_by(correo=correo).first():
            nuevo = Usuario(nombre=nombre, correo=correo, rol_id=roles[rol_nombre])
            nuevo.set_password(password)
            db.session.add(nuevo)
            creados.append(correo)

    db.session.commit()
    return jsonify({
        "mensaje": "Usuarios iniciales verificados/creados correctamente",
        "usuarios_creados": creados
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    correo = data.get("correo")
    password = data.get("password")

    if not correo or not password:
        return jsonify({"error": "Debe ingresar correo y contraseña"}), 400

    usuario = Usuario.query.filter_by(correo=correo, activo=True).first()
    if not usuario or not usuario.check_password(password):
        return jsonify({"error": "Credenciales inválidas"}), 401

    token = create_access_token(
        identity=str(usuario.id),
        additional_claims={"rol": usuario.rol.nombre, "nombre": usuario.nombre}
    )

    return jsonify({
        "access_token": token,
        "usuario": usuario.to_dict()
    }), 200


@auth_bp.route("/usuarios", methods=["GET", "POST"])
@jwt_required()
def gestionar_usuarios():
    claims = get_jwt()
    if claims.get("rol") != "ADMIN":
        return jsonify({"error": "Acceso denegado: solo el Administrador puede gestionar usuarios"}), 403

    if request.method == "GET":
        usuarios = Usuario.query.all()
        return jsonify([u.to_dict() for u in usuarios]), 200

    data = request.get_json() or {}
    rol = Rol.query.filter_by(nombre=data.get("rol", "").upper()).first()
    if not rol:
        return jsonify({"error": "Rol inválido. Use ADMIN, RRHH o SEGURIDAD"}), 400

    if Usuario.query.filter_by(correo=data.get("correo")).first():
        return jsonify({"error": "El correo ya está registrado"}), 409

    nuevo = Usuario(
        nombre=data["nombre"],
        correo=data["correo"],
        rol_id=rol.id
    )
    nuevo.set_password(data["password"])
    db.session.add(nuevo)
    db.session.commit()

    return jsonify({"mensaje": "Usuario creado", "usuario": nuevo.to_dict()}), 201