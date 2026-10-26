from flask import Flask, jsonify
from config import Config
from src.extensions import init_extensions


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    init_extensions(app)

    @app.route('/health')
    def health():
        return jsonify({'status': 'OK', 'servicio': 'SIGIP API'})

    return app


if __name__ == '__main__':
    create_app().run(debug=True)