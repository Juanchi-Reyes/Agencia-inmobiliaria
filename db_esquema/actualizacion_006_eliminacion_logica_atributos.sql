-- ============================================================
-- ACTUALIZACION 006
-- ELIMINACION LOGICA DE CARACTERISTICAS Y ESTANCIAS
-- ============================================================

USE inmobiliaria;

ALTER TABLE caracteristica
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

ALTER TABLE estancia
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

ALTER TABLE inmueble_caracteristica
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

ALTER TABLE vivienda_estancia
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;


-- VALIDAR LAS NUEVAS COLUMNAS

SHOW COLUMNS FROM caracteristica LIKE 'activo';

SHOW COLUMNS FROM estancia LIKE 'activo';

SHOW COLUMNS FROM inmueble_caracteristica LIKE 'activo';

SHOW COLUMNS FROM vivienda_estancia LIKE 'activo';


-- VALIDAR LOS REGISTROS EXISTENTES

SELECT * FROM caracteristica;

SELECT * FROM estancia;

SELECT * FROM inmueble_caracteristica;

SELECT * FROM vivienda_estancia;