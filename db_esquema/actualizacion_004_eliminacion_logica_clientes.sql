-- ============================================================
-- ACTUALIZACION 004
-- ELIMINACION LOGICA DE CLIENTES
-- ============================================================

USE inmobiliaria;

ALTER TABLE cliente
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

-- Verificar la estructura.

SHOW COLUMNS FROM cliente LIKE 'activo';

-- Verificar los registros existentes.

SELECT
    id_cliente,
    nombre,
    telefono,
    usuario_id,
    activo
FROM cliente;
