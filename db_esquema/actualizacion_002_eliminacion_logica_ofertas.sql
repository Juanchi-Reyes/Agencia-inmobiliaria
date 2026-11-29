-- ============================================================
-- ACTUALIZACION 002
-- ELIMINACION LOGICA DE OFERTAS COMERCIALES
-- ============================================================

USE inmobiliaria;

ALTER TABLE oferta
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

-- Verificar la estructura de la tabla.

SHOW COLUMNS FROM oferta LIKE 'activo';

-- Verificar los registros existentes.

SELECT
    id_oferta,
    id_inmueble,
    modalidad,
    precio,
    a_convenir,
    activo
FROM oferta;