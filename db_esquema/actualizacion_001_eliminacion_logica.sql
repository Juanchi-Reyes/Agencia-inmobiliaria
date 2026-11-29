-- ============================================================
-- ACTUALIZACION 001
-- ELIMINACION LOGICA DE INMUEBLES
-- ============================================================

USE inmobiliaria;

ALTER TABLE inmueble
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

-- Verificar la nueva columna.

SHOW COLUMNS FROM inmueble LIKE 'activo';

-- Verificar los registros existentes.

SELECT
    id_inmueble,
    referencia,
    tipo,
    activo
FROM inmueble;