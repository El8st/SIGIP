from src.extensions import db
from datetime import datetime


class Aspirante(db.Model):
    __tablename__ = 'aspirantes'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    documento = db.Column(db.String(30), unique=True, nullable=False)
    cargo_aspirado = db.Column(db.String(100), nullable=False)
    estado = db.Column(
        db.Enum('pendiente', 'en_evaluacion', 'apto', 'no_apto'),
        nullable=False, default='pendiente')
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {'id': self.id, 'nombre': self.nombre,
                'documento': self.documento,
                'cargo_aspirado': self.cargo_aspirado,
                'estado': self.estado}