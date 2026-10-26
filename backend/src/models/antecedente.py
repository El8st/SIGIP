from src.extensions import db


class Antecedente(db.Model):
    __tablename__ = 'antecedentes'

    id = db.Column(db.Integer, primary_key=True)
    aspirante_id = db.Column(db.Integer, db.ForeignKey('aspirantes.id'), nullable=False)
    verificado_por = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    aplica_entrevista = db.Column(db.Boolean, nullable=False)
    evidencia_archivo = db.Column(db.String(255), nullable=False)
    observacion = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.Date, nullable=False)

    def to_dict(self):
        return {'id': self.id, 'aspirante_id': self.aspirante_id,
                'aplica_entrevista': self.aplica_entrevista,
                'evidencia_archivo': self.evidencia_archivo,
                'observacion': self.observacion,
                'fecha': self.fecha.isoformat() if self.fecha else None}