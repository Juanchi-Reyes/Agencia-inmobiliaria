USE inmobiliaria;

CREATE TABLE IF NOT EXISTS inmueble_imagen (

    id_imagen INT AUTO_INCREMENT PRIMARY KEY,

    id_inmueble INT NOT NULL,

    ruta_imagen VARCHAR(255) NOT NULL UNIQUE,

    descripcion VARCHAR(150) NOT NULL DEFAULT '',

    es_principal BOOLEAN NOT NULL DEFAULT FALSE,

    ancho INT UNSIGNED NOT NULL,

    alto INT UNSIGNED NOT NULL,

    fecha_carga DATETIME(6) NOT NULL,

    activo BOOLEAN NOT NULL DEFAULT TRUE,

    principal_activa INT
        GENERATED ALWAYS AS (
            CASE
                WHEN activo = TRUE
                     AND es_principal = TRUE
                THEN id_inmueble
                ELSE NULL
            END
        ) PERSISTENT,

    CONSTRAINT uq_imagen_principal_activa
        UNIQUE (principal_activa),

    CONSTRAINT chk_imagen_principal
        CHECK (
            activo = TRUE
            OR es_principal = FALSE
        ),

    CONSTRAINT chk_imagen_dimensiones
        CHECK (
            ancho > 0
            AND alto > 0
        ),

    CONSTRAINT fk_imagen_inmueble
        FOREIGN KEY (id_inmueble)
        REFERENCES inmueble(id_inmueble)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT,

    INDEX idx_imagen_inmueble_activo (
        id_inmueble,
        activo
    )

) ENGINE=InnoDB;

SHOW CREATE TABLE inmueble_imagen;

SELECT COUNT(*) AS total_imagenes
FROM inmueble_imagen;