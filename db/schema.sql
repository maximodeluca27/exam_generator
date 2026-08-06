-- Esquema del banco de preguntas y generador de parciales

CREATE TABLE IF NOT EXISTS temas (
    id SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS preguntas (
    id SERIAL PRIMARY KEY,
    tema_id INTEGER REFERENCES temas(id) ON DELETE SET NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('numerica', 'conceptual', 'desarrollo', 'multiple_choice')),
    enunciado TEXT NOT NULL,               -- puede contener placeholders tipo {a}, {b}
    dificultad TEXT NOT NULL DEFAULT 'media' CHECK (dificultad IN ('baja', 'media', 'alta')),
    pauta_correccion TEXT,                 -- para preguntas conceptuales/desarrollo
    formula_respuesta TEXT,                -- expresion sympy para preguntas numericas, ej "2*a - b"
    creado_en TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS parametros_numericos (
    id SERIAL PRIMARY KEY,
    pregunta_id INTEGER NOT NULL REFERENCES preguntas(id) ON DELETE CASCADE,
    nombre_variable TEXT NOT NULL,         -- ej "a", "b" (detectado del enunciado, ej {a})
    valor_min NUMERIC NOT NULL,
    valor_max NUMERIC NOT NULL,
    es_entero BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE(pregunta_id, nombre_variable)
);

CREATE TABLE IF NOT EXISTS examenes (
    id SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL,
    tipo TEXT NOT NULL DEFAULT 'parcial_1' CHECK (tipo IN ('parcial_1', 'parcial_2', 'final')),
    periodo TEXT,                          -- ej "1C2026", "2C2026" (para agrupar por cuatrimestre)
    fecha DATE,
    creado_en TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS examenes_preguntas (
    id SERIAL PRIMARY KEY,
    examen_id INTEGER NOT NULL REFERENCES examenes(id) ON DELETE CASCADE,
    pregunta_id INTEGER NOT NULL REFERENCES preguntas(id),
    enunciado_generado TEXT NOT NULL,      -- enunciado con los numeros ya sustituidos
    respuesta_generada TEXT                -- respuesta recalculada para esta variante
);

CREATE TABLE IF NOT EXISTS resultados_por_pregunta (
    id SERIAL PRIMARY KEY,
    examen_pregunta_id INTEGER NOT NULL REFERENCES examenes_preguntas(id) ON DELETE CASCADE,
    alumno TEXT NOT NULL,
    puntos_obtenidos NUMERIC(5,2) NOT NULL,
    puntos_posibles NUMERIC(5,2) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_preguntas_tema ON preguntas(tema_id);
CREATE INDEX IF NOT EXISTS idx_examenes_preguntas_examen ON examenes_preguntas(examen_id);
CREATE INDEX IF NOT EXISTS idx_resultados_examen_pregunta ON resultados_por_pregunta(examen_pregunta_id);
