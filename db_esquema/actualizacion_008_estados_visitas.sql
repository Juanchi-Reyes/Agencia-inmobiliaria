USE inmobiliaria;

ALTER TABLE visita
    ADD COLUMN IF NOT EXISTS estado VARCHAR(10)
        NOT NULL DEFAULT 'CONFIRMADA'
        CHECK (
            estado IN (
                'PENDIENTE',
                'CONFIRMADA',
                'REALIZADA',
                'CANCELADA'
            )
        )
    AFTER activo;

SHOW COLUMNS FROM visita LIKE 'estado';

SELECT
    id_visita,
    id_cliente,
    id_inmueble,
    fecha_hora,
    activo,
    estado
FROM visita;

SELECT estado, COUNT(*) AS cantidad
FROM visita
GROUP BY estado;
