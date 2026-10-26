from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from src.extensions import db
from src.models.usuario import Usuario, ROLES

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    if not all(k in data for k in ('nombre', 'email', 'password', 'rol')):
        return jsonify({'message': 'Faltan campos requeridos'}), 400
    if data['rol'] not in ROLES:
        return jsonify({'message': 'Rol inválido'}), 400
    if Usuario.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'El email ya está registrado'}), 409

    usuario = Usuario(nombre=data['nombre'], email=data['email'], rol=data['rol'])
    usuario.set_password(data['password'])
    db.session.add(usuario)
    db.session.commit()
    return jsonify({'usuario': usuario.to_dict()}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    usuario = Usuario.query.filter_by(email=data.get('email')).first()
    if not usuario or not usuario.check_password(data.get('password', '')):
        return jsonify({'message': 'Credenciales inválidas'}), 401

    token = create_access_token(identity=str(usuario.id))
    return jsonify({'access_token': token, 'usuario': usuario.to_dict()})