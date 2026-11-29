-- ============================================================
-- ACTUALIZACION 003
-- ELIMINACION LOGICA DE PROPIETARIOS
-- ============================================================

USE inmobiliaria;

ALTER TABLE propietario
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

-- Verificar la nueva columna.

SHOW COLUMNS FROM propietario LIKE 'activo';

-- Verificar los registros existentes.

SELECT
    id_propietario,
    nombre,
    telefono,
    activo
FROM propietario;