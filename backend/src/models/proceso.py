from datetime import datetime
from src.extensions import db


class Aspirante(db.Model):
    __tablename__ = "aspirantes"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre_completo = db.Column(db.String(120), nullable=False)
    documento = db.Column(db.String(30), nullable=False, unique=True)
    correo_aspirante = db.Column(db.String(100))
    cargo_postulado = db.Column(db.String(100), nullable=False)
    area_solicitante = db.Column(db.String(100), nullable=False)
    correo_jefe_area = db.Column(db.String(100), nullable=False)
    puntaje_total = db.Column(db.Numeric(5, 2), default=0.00)
    estado = db.Column(
        db.Enum(
            "PENDIENTE_PRUEBA",
            "APLICA_TECNICAMENTE",
            "NO_APLICA",
            "ANTECEDENTES_APROBADOS",
            "ANTECEDENTES_RECHAZADOS",
            "NOTIFICADO_JEFE",
        ),
        default="PENDIENTE_PRUEBA",
    )
    registrado_por = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

    calificaciones = db.relationship("Calificacion", back_populates="aspirante", cascade="all, delete-orphan")
    estudio_antecedentes = db.relationship("EstudioAntecedentes", back_populates="aspirante", uselist=False, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "nombre_completo": self.nombre_completo,
            "documento": self.documento,
            "correo_aspirante": self.correo_aspirante,
            "cargo_postulado": self.cargo_postulado,
            "area_solicitante": self.area_solicitante,
            "correo_jefe_area": self.correo_jefe_area,
            "puntaje_total": float(self.puntaje_total or 0),
            "estado": self.estado,
        }


class Pregunta(db.Model):
    __tablename__ = "preguntas"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    categoria = db.Column(db.String(50), nullable=False)
    enunciado = db.Column(db.Text, nullable=False)
    activa = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            "id": self.id,
            "categoria": self.categoria,
            "enunciado": self.enunciado,
            "activa": self.activa,
        }


class Calificacion(db.Model):
    __tablename__ = "calificaciones"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    aspirante_id = db.Column(db.Integer, db.ForeignKey("aspirantes.id", ondelete="CASCADE"), nullable=False)
    pregunta_id = db.Column(db.Integer, db.ForeignKey("preguntas.id"), nullable=False)
    puntaje = db.Column(db.Numeric(2, 1), nullable=False)  # 1.0, 0.5 o 0.0
    observacion = db.Column(db.String(255))
    evaluado_por = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    fecha_evaluacion = db.Column(db.DateTime, default=datetime.utcnow)

    aspirante = db.relationship("Aspirante", back_populates="calificaciones")
    pregunta = db.relationship("Pregunta")


class EstudioAntecedentes(db.Model):
    __tablename__ = "estudios_antecedentes"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    aspirante_id = db.Column(db.Integer, db.ForeignKey("aspirantes.id", ondelete="CASCADE"), nullable=False, unique=True)
    aprobado = db.Column(db.Boolean, nullable=False)
    ruta_evidencia = db.Column(db.String(255), nullable=False)
    observaciones = db.Column(db.Text)
    validado_por = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    correo_enviado_jefe = db.Column(db.Boolean, default=False)
    fecha_validacion = db.Column(db.DateTime, default=datetime.utcnow)

    aspirante = db.relationship("Aspirante", back_populates="estudio_antecedentes")

    def to_dict(self):
        return {
            "id": self.id,
            "aspirante_id": self.aspirante_id,
            "aprobado": self.aprobado,
            "ruta_evidencia": self.ruta_evidencia,
            "observaciones": self.observaciones,
            "correo_enviado_jefe": self.correo_enviado_jefe,
            "fecha_validacion": self.fecha_validacion.isoformat() if self.fecha_validacion else None,
        }