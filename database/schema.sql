CREATE DATABASE IF NOT EXISTS sigip_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sigip_db;

-- 1. Tabla de Roles (Administrador, Recursos Humanos, Oficial de Seguridad)
CREATE TABLE roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL UNIQUE -- 'ADMIN', 'RRHH', 'SEGURIDAD'
);

-- 2. Tabla de Usuarios del Sistema
CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    rol_id INT NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (rol_id) REFERENCES roles(id)
);

-- 3. Tabla de Aspirantes / Entrevistados
CREATE TABLE aspirantes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre_completo VARCHAR(120) NOT NULL,
    documento VARCHAR(30) NOT NULL UNIQUE,
    correo_aspirante VARCHAR(100),
    cargo_postulado VARCHAR(100) NOT NULL,
    area_solicitante VARCHAR(100) NOT NULL,
    correo_jefe_area VARCHAR(100) NOT NULL, -- A quien se enviará el correo final
    puntaje_total DECIMAL(5,2) DEFAULT 0.00,
    estado ENUM(
        'PENDIENTE_PRUEBA',
        'APLICA_TECNICAMENTE',
        'NO_APLICA',
        'ANTECEDENTES_APROBADOS',
        'ANTECEDENTES_RECHAZADOS',
        'NOTIFICADO_JEFE'
    ) DEFAULT 'PENDIENTE_PRUEBA',
    registrado_por INT NOT NULL,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (registrado_por) REFERENCES usuarios(id)
);

-- 4. Banco de Preguntas Técnicas
CREATE TABLE preguntas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    categoria VARCHAR(50) NOT NULL, -- Ej: Ofimática, Bases de Datos, Lógica
    enunciado TEXT NOT NULL,
    activa BOOLEAN DEFAULT TRUE
);

-- 5. Calificaciones por Pregunta (Rúbrica: 1, 0.5 o 0)
CREATE TABLE calificaciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    aspirante_id INT NOT NULL,
    pregunta_id INT NOT NULL,
    puntaje DECIMAL(2,1) NOT NULL CHECK (puntaje IN (0.0, 0.5, 1.0)),
    observacion VARCHAR(255),
    evaluado_por INT NOT NULL,
    fecha_evaluacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (aspirante_id) REFERENCES aspirantes(id) ON DELETE CASCADE,
    FOREIGN KEY (pregunta_id) REFERENCES preguntas(id),
    FOREIGN KEY (evaluado_por) REFERENCES usuarios(id)
);

-- 6. Estudio de Antecedentes (Oficial de Seguridad)
CREATE TABLE estudios_antecedentes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    aspirante_id INT NOT NULL UNIQUE,
    aprobado BOOLEAN NOT NULL,
    ruta_evidencia VARCHAR(255) NOT NULL, -- Archivo PDF/imagen del estudio
    observaciones TEXT,
    validado_por INT NOT NULL,
    correo_enviado_jefe BOOLEAN DEFAULT FALSE,
    fecha_validacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (aspirante_id) REFERENCES aspirantes(id) ON DELETE CASCADE,
    FOREIGN KEY (validado_por) REFERENCES usuarios(id)
);

-- Datos iniciales: Los 3 roles base y usuarios de prueba
INSERT INTO roles (nombre) VALUES ('ADMIN'), ('RRHH'), ('SEGURIDAD');

-- BANCO DE PREGUNTAS ESTANDARIZADO (52 TOTAL)

-- 1. SQL (15 preguntas: Básico a Intermedio)
INSERT INTO preguntas (categoria, enunciado) VALUES
('SQL', 'Pregunta 1: Diferencia entre las cláusulas WHERE y HAVING en una consulta.'),
('SQL', 'Pregunta 2: Consulta básica SELECT con filtros AND / OR y ordenamiento ORDER BY.'),
('SQL', 'Pregunta 3: Uso de funciones de agregación (COUNT, SUM, AVG) junto con GROUP BY.'),
('SQL', 'Pregunta 4: Diferencia práctica entre INNER JOIN y LEFT JOIN.'),
('SQL', 'Pregunta 5: Uso de DISTINCT y LIMIT / TOP para evitar duplicados y acotar resultados.'),
('SQL', 'Pregunta 6: Diferencia entre los comandos DELETE, TRUNCATE y DROP.'),
('SQL', 'Pregunta 7: Concepto y utilidad de una Llave Primaria (PRIMARY KEY) y Foránea (FOREIGN KEY).'),
('SQL', 'Pregunta 8: Uso de operadores LIKE, IN y BETWEEN en filtros de búsqueda.'),
('SQL', 'Pregunta 9: Manejo de valores nulos con IS NULL e IS NOT NULL.'),
('SQL', 'Pregunta 10: Uso de alias (AS) y concatenación de columnas en consultas.'),
('SQL', 'Pregunta 11: Creación de una subconsulta básica dentro de una cláusula WHERE.'),
('SQL', 'Pregunta 12: Uso de condicionales CASE WHEN dentro de un SELECT.'),
('SQL', 'Pregunta 13: Concepto de índices (INDEX) y cuándo conviene crearlos.'),
('SQL', 'Pregunta 14: Diferencia entre UNION y UNION ALL al combinar resultados.'),
('SQL', 'Pregunta 15: Resolución de caso práctico: Consulta con cruce de 3 tablas y filtro por fecha.');

-- 2. OFIMÁTICA - EXCEL Y WORD (15 preguntas)
INSERT INTO preguntas (categoria, enunciado) VALUES
('Ofimática', 'Pregunta 1 (Excel): Uso de la función BUSCARV / BUSCARX para cruzar información entre hojas.'),
('Ofimática', 'Pregunta 2 (Excel): Construcción de una fórmula condicional SI (IF) simple y anidada.'),
('Ofimática', 'Pregunta 3 (Excel): Diferencia entre referencias relativas (A1) y absolutas ($A$1).'),
('Ofimática', 'Pregunta 4 (Excel): Uso de funciones SUMAR.SI y CONTAR.SI con criterios específicos.'),
('Ofimática', 'Pregunta 5 (Excel): Creación y configuración básica de una Tabla Dinámica.'),
('Ofimática', 'Pregunta 6 (Excel): Aplicación de Formato Condicional basado en reglas o valores.'),
('Ofimática', 'Pregunta 7 (Excel): Limpieza de datos: Eliminar duplicados y usar Texto en columnas.'),
('Ofimática', 'Pregunta 8 (Excel): Validación de datos para crear listas desplegables en celdas.'),
('Ofimática', 'Pregunta 9 (Excel): Identificación y manejo de errores comunes (#N/A, #VALOR!, #DIV/0!).'),
('Ofimática', 'Pregunta 10 (Word): Generación automática de Tabla de Contenido mediante estilos de título.'),
('Ofimática', 'Pregunta 11 (Word): Uso de Combinación de Correspondencia (Mail Merge) con base en Excel.'),
('Ofimática', 'Pregunta 12 (Word): Manejo de saltos de sección para alternar orientación vertical y horizontal.'),
('Ofimática', 'Pregunta 13 (Word): Control de cambios y gestión de comentarios en revisión de documentos.'),
('Ofimática', 'Pregunta 14 (Word): Configuración de encabezados y pies de página diferentes en primera página.'),
('Ofimática', 'Pregunta 15 (Ofimática): Exportación, protección con contraseña y manejo de formatos PDF.');

-- 3. LECTURA CRÍTICA (10 preguntas de referencia sobre el documento empresarial)
INSERT INTO preguntas (categoria, enunciado) VALUES
('Lectura Crítica', 'Pregunta 1: Identificación de la idea principal y propósito central del texto.'),
('Lectura Crítica', 'Pregunta 2: Comprensión literal de datos y hechos clave mencionados en el documento.'),
('Lectura Crítica', 'Pregunta 3: Inferencia sobre las causas de la problemática planteada en el caso.'),
('Lectura Crítica', 'Pregunta 4: Interpretación del significado de términos técnicos según el contexto.'),
('Lectura Crítica', 'Pregunta 5: Identificación de la postura o intención comunicativa del autor.'),
('Lectura Crítica', 'Pregunta 6: Relación lógica entre dos párrafos o argumentos del texto.'),
('Lectura Crítica', 'Pregunta 7: Deducción de consecuencias a partir de las condiciones expuestas.'),
('Lectura Crítica', 'Pregunta 8: Evaluación de la validez de una afirmación frente a la evidencia del texto.'),
('Lectura Crítica', 'Pregunta 9: Síntesis de conclusiones aplicables al contexto operativo de la empresa.'),
('Lectura Crítica', 'Pregunta 10: Resolución de pregunta de análisis crítico sobre el escenario planteado.');

-- 4. RAZONAMIENTO LÓGICO Y PATRONES (12 preguntas de referencia al cuadernillo)
INSERT INTO preguntas (categoria, enunciado) VALUES
('Razonamiento Lógico', 'Pregunta 1 (Cuadernillo): Encuentra la figura que completa la secuencia visual.'),
('Razonamiento Lógico', 'Pregunta 2 (Cuadernillo): Identifica el patrón de rotación y cambio de forma.'),
('Razonamiento Lógico', 'Pregunta 3 (Cuadernillo): Completa la matriz gráfica 3x3 según la regla lógica.'),
('Razonamiento Lógico', 'Pregunta 4 (Cuadernillo): Encuentra la figura que no corresponde al grupo.'),
('Razonamiento Lógico', 'Pregunta 5 (Cuadernillo): Deduce el siguiente elemento en la serie de símbolos.'),
('Razonamiento Lógico', 'Pregunta 6 (Cuadernillo): Identifica el patrón de simetría o espejo en las figuras.'),
('Razonamiento Lógico', 'Pregunta 7 (Cuadernillo): Encuentra el número o símbolo faltante siguiendo el patrón lógico.'),
('Razonamiento Lógico', 'Pregunta 8 (Cuadernillo): Secuencia de superposición y resta de elementos gráficos.'),
('Razonamiento Lógico', 'Pregunta 9 (Cuadernillo): Analogía visual (A es a B como C es a...).'),
('Razonamiento Lógico', 'Pregunta 10 (Cuadernillo): Patrón de desplazamiento de puntos o sombras en cuadrícula.'),
('Razonamiento Lógico', 'Pregunta 11 (Cuadernillo): Deducción lógica de posiciones y orden de elementos.'),
('Razonamiento Lógico', 'Pregunta 12 (Cuadernillo): Resolución del acertijo final de patrones combinados.');