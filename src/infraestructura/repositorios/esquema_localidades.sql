-- Esquema relacional para CU-03 (localidades)
-- Se ejecuta después de esquema_eventos.sql, en Supabase / PostgreSQL, sin destruir datos existentes.

CREATE TABLE IF NOT EXISTS localidades (
    id UUID PRIMARY KEY,
    evento_id UUID NOT NULL REFERENCES eventos (id),
    nombre TEXT NOT NULL,
    aforo BIGINT NOT NULL,
    precio BIGINT NOT NULL,
    CONSTRAINT chk_localidades_nombre_no_vacio CHECK (btrim(nombre, E' \t\n\r') <> ''),
    CONSTRAINT chk_localidades_aforo CHECK (aforo >= 1),
    CONSTRAINT chk_localidades_precio CHECK (precio >= 0)
);

-- El nombre no se repite dentro de un evento, sin distinguir mayúsculas.
CREATE UNIQUE INDEX IF NOT EXISTS uq_localidades_evento_nombre
    ON localidades (evento_id, lower(nombre));
