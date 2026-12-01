USE inmobiliaria;

CREATE TABLE IF NOT EXISTS visita_ficha (

    id_visita INT NOT NULL PRIMARY KEY,

    archivo_pdf MEDIUMBLOB NOT NULL,

    fecha_emision DATETIME(6) NOT NULL,

    CONSTRAINT fk_visita_ficha_visita

        FOREIGN KEY (id_visita)

        REFERENCES visita(id_visita)

        ON DELETE RESTRICT

        ON UPDATE CASCADE

) ENGINE=InnoDB;

SHOW CREATE TABLE visita_ficha;

SELECT COUNT(*) AS total_fichas
FROM visita_ficha;