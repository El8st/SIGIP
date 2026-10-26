from functools import wraps
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.usuario import Usuario


def get_current_user():
    return Usuario.query.get(int(get_jwt_identity()))


def role_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        @jwt_required()
        def decorated(*args, **kwargs):
            user = get_current_user()
            if not user:
                return jsonify({'message': 'Usuario no encontrado'}), 404
            if user.rol not in allowed_roles:
                return jsonify({'message': 'Acceso denegado',
                                'required_roles': list(allowed_roles),
                                'user_role': user.rol}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator