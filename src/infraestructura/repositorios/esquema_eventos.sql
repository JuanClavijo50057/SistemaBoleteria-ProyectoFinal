-- Esquema relacional inicial para CU-02 (eventos)
-- Ejecutable en Supabase / PostgreSQL sin destruir datos existentes.

CREATE TABLE IF NOT EXISTS eventos (
    id UUID PRIMARY KEY,
    nombre TEXT NOT NULL,
    tipo TEXT NOT NULL,
    fecha DATE NOT NULL,
    hora_inicio TIME WITHOUT TIME ZONE NOT NULL,
    lugar TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'BORRADOR',
    CONSTRAINT chk_eventos_nombre_no_vacio CHECK (btrim(nombre, E' \t\n\r') <> ''),
    CONSTRAINT chk_eventos_tipo CHECK (tipo IN ('CONCIERTO', 'OBRA_TEATRO', 'CONFERENCIA')),
    CONSTRAINT chk_eventos_lugar_no_vacio CHECK (btrim(lugar, E' \t\n\r') <> ''),
    CONSTRAINT chk_eventos_estado CHECK (estado IN ('BORRADOR', 'PUBLICADO', 'CANCELADO', 'FINALIZADO', 'ELIMINADO'))
);
