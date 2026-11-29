-- ============================================================
-- ACTUALIZACION 005
-- ELIMINACION LOGICA DE VISITAS
-- ============================================================

USE inmobiliaria;

ALTER TABLE visita
ADD COLUMN IF NOT EXISTS activo
    BOOLEAN NOT NULL DEFAULT TRUE;

-- Verificar la estructura.

SHOW COLUMNS FROM visita LIKE 'activo';

-- Verificar los registros existentes.

SELECT
    id_visita,
    id_inmueble,
    id_cliente,
    fecha_hora,
    comentario,
    activo
FROM visita;
