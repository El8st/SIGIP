@'
# 🛡️ SIGIP — Sistema Integral de Gestión de Incorporación de Personal

![Estado](https://img.shields.io/badge/Estado-Producci%C3%B3n-success?style=for-the-badge)
![Backend](https://img.shields.io/badge/Backend-Python%20%7C%20Flask-blue?style=for-the-badge&logo=flask)
![Database](https://img.shields.io/badge/Base%20de%20Datos-MySQL%20(Railway)-orange?style=for-the-badge&logo=mysql)
![Frontend](https://img.shields.io/badge/Frontend-PWA%20%7C%20Bootstrap%205-purple?style=for-the-badge)

Sistema web corporativo diseñado para **Softland** con el propósito de digitalizar, automatizar y auditar el flujo completo de evaluación técnica, validación de antecedentes de seguridad y emisión de dictámenes de incorporación de aspirantes y aprendices, eliminando procesos manuales en papel y hojas de cálculo dispersas.

---

## 🌐 Despliegue en Vivo (Producción)

* **Aplicación Web (Frontend - GitHub Pages):** 👉 [https://el8st.github.io/SIGIP/frontend/](https://el8st.github.io/SIGIP/frontend/)
* **API REST (Backend - Railway):** 👉 [https://sigip-production.up.railway.app/health](https://sigip-production.up.railway.app/health)

### 🔑 Credenciales de Acceso (Entorno de Demostración)

| Rol del Sistema | Correo Electrónico | Contraseña | Alcance Operativo |
| :--- | :--- | :--- | :--- |
| **Administrador** | `admin@sigip.com` | `Admin123*` | Gestión total de usuarios, roles, banco de preguntas y auditoría. |
| **Gestión Humana (RR. HH.)** | `rrhh1@sigip.com` | `Rrhh123*` | Registro de aspirantes, aplicación de pruebas técnicas, calificación automática y consolidado. |
| **Seguridad de la Información** | `seguridad@sigip.com` | `Seguridad123*` | Estudio de antecedentes, carga de evidencias documentales y emisión de concepto final. |

---

## 🔄 Flujo Operativo del Sistema

1. **Registro y Perfilamiento (RR. HH.):** Gestión Humana registra los datos del aspirante y habilita la evaluación correspondiente al cargo.
2. **Evaluación Técnica Automatizada:** El sistema presenta preguntas aleatorizadas desde el banco de datos (SQL, Ofimática, Lectura Crítica y Lógica) y calcula el puntaje automáticamente (`1.0`, `0.5` o `0.0`).
3. **Filtro de Aprobación (Umbral $\ge$ 60%):** Si el aspirante alcanza o supera el **60%**, su estado cambia automáticamente a **`Aplica técnicamente`** y se habilita para revisión de seguridad.
4. **Estudio de Antecedentes (Seguridad):** El área de Seguridad de la Información verifica antecedentes, adjunta soportes y emite el dictamen de viabilidad.
5. **Notificación y Trazabilidad:** Generación de reporte consolidado y notificación al líder de área para la decisión final de contratación.

---

## 🏗️ Arquitectura y Tecnologías Implementadas

* **Backend:** Python 3, Flask, Flask-SQLAlchemy, Flask-JWT-Extended (autenticación basada en tokens y control de acceso por roles RBAC), Flask-CORS y Gunicorn.
* **Base de Datos:** MySQL relacional desplegada en la nube (**Railway**) con esquema normalizado (`usuarios`, `roles`, `aspirantes`, `preguntas`, `calificaciones`, `estudios_antecedentes`).
* **Frontend:** HTML5, CSS3, JavaScript (ES6+ Fetch API), Bootstrap 5 y soporte **PWA (Progressive Web App)** con *Service Worker* y *Manifest* para instalación en escritorio y dispositivos móviles.
* **Infraestructura Cloud:** Despliegue continuo mediante **GitHub** + **Railway** (API y MySQL) + **GitHub Pages** (Interfaz Web).

---

## 📁 Estructura del Repositorio

```text
SIGIP/
├── backend/                # API REST en Python / Flask
│   ├── src/
│   │   ├── models/         # Modelos relacionales SQLAlchemy
│   │   ├── routes/         # Blueprints (auth, rrhh, seguridad)
│   │   └── extensions.py   # Inicialización de DB y JWT
│   ├── app.py              # Punto de entrada de la aplicación Flask
│   ├── config.py           # Configuración de entorno y conexión MySQL
│   └── requirements.txt    # Dependencias de Python
├── database/
│   └── schema.sql          # Script DDL y DML con roles y banco de 52 preguntas
├── frontend/               # Interfaz Web Progresiva (PWA)
│   ├── index.html          # Pantalla de inicio de sesión
│   ├── dashboard.html      # Panel operativo por roles
│   ├── app.js              # Lógica de consumo de API y estado
│   ├── styles.css          # Identidad visual corporativa
│   ├── manifest.json       # Configuración PWA instalable
│   └── sw.js               # Service Worker
└── README.md               # Documentación técnica del proyecto
