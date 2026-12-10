-- Esquema de boletas para CU-12. Ejecutar después de esquema_reservas.sql.
-- No elimina tablas ni registros.

CREATE TABLE IF NOT EXISTS public.boletas (
    id UUID PRIMARY KEY,
    reserva_id UUID NOT NULL REFERENCES public.reservas (id) ON DELETE RESTRICT,
    codigo TEXT NOT NULL UNIQUE,
    imagen_qr BYTEA NOT NULL,
    valor BIGINT NOT NULL,
    con_descuento BOOLEAN NOT NULL,
    estado TEXT NOT NULL,
    CONSTRAINT chk_boletas_valor CHECK (valor >= 0),
    CONSTRAINT chk_boletas_estado CHECK (estado IN ('EMITIDA', 'ANULADA'))
);

CREATE INDEX IF NOT EXISTS idx_boletas_reserva
    ON public.boletas (reserva_id);

ALTER TABLE public.boletas ENABLE ROW LEVEL SECURITY;
