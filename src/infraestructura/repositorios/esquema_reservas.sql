-- Esquema relacional para CU-15 (reservas)
-- Se ejecuta después de esquema_localidades.sql, en Supabase / PostgreSQL, sin destruir datos existentes.

-- comprador_id no tiene llave foránea todavía: la agrega el CU que cree la tabla compradores.
CREATE TABLE IF NOT EXISTS reservas (
    id UUID PRIMARY KEY,
    comprador_id UUID NOT NULL,
    evento_id UUID NOT NULL REFERENCES eventos (id),
    localidad_id UUID NOT NULL REFERENCES localidades (id),
    cantidad INTEGER NOT NULL,
    total BIGINT NOT NULL,
    descuento_aplicado BIGINT NOT NULL DEFAULT 0,
    creada_en TIMESTAMPTZ NOT NULL,
    expira_en TIMESTAMPTZ NOT NULL,
    estado TEXT NOT NULL DEFAULT 'VIGENTE',
    CONSTRAINT chk_reservas_cantidad CHECK (cantidad BETWEEN 1 AND 4),
    CONSTRAINT chk_reservas_total CHECK (total >= 0),
    CONSTRAINT chk_reservas_descuento CHECK (descuento_aplicado >= 0),
    CONSTRAINT chk_reservas_plazo CHECK (expira_en > creada_en),
    CONSTRAINT chk_reservas_estado
        CHECK (estado IN ('VIGENTE', 'PAGADA', 'VENCIDA', 'ANULADA', 'CANCELADA'))
);

-- La expiración busca las reservas vigentes cuyo plazo ya se cumplió.
CREATE INDEX IF NOT EXISTS idx_reservas_estado_expira_en
    ON reservas (estado, expira_en);
