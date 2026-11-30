-- ============================================================
-- ACTUALIZACION 007
-- ELIMINACION LOGICA DE OFICINAS Y ZONAS
-- ============================================================

USE inmobiliaria;

ALTER TABLE oficina
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

ALTER TABLE zona
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

-- VALIDAR LAS COLUMNAS

SHOW COLUMNS FROM oficina LIKE 'activo';

SHOW COLUMNS FROM zona LIKE 'activo';

-- VALIDAR LOS REGISTROS EXISTENTES

SELECT * FROM oficina;

SELECT * FROM zona;