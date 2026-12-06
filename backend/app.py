from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from src.extensions import init_extensions
from src import models
from src.routes.auth import auth_bp
from src.routes.rrhh import rrhh_bp
from src.routes.seguridad import seguridad_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    init_extensions(app)
    CORS(app, resources={r"/*": {"origins": "*"}})

    # Registro de rutas (Blueprints)
    app.register_blueprint(auth_bp)
    app.register_blueprint(rrhh_bp, url_prefix="/api/rrhh")
    app.register_blueprint(seguridad_bp, url_prefix="/api/seguridad")

    @app.route("/health")
    def health():
        return jsonify({"status": "OK", "servicio": "SIGIP API"})

    return app

if __name__ == "__main__":
    create_app().run(debug=True)