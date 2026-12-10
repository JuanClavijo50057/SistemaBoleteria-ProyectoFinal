-- Esquema inicial de pagos para CU-10. Ejecutar después de esquema_reservas.sql
-- y migracion_reservas_total_nullable.sql. No elimina tablas ni registros.

CREATE TABLE IF NOT EXISTS public.pagos (
    id UUID PRIMARY KEY,
    reserva_id UUID NOT NULL REFERENCES public.reservas (id) ON DELETE RESTRICT,
    monto BIGINT NOT NULL,
    pasarela TEXT NOT NULL,
    referencia_externa TEXT NULL,
    estado TEXT NOT NULL,
    creado_en TIMESTAMPTZ NOT NULL,
    clave_idempotencia UUID NOT NULL UNIQUE,
    resultado_pendiente TEXT NULL,
    emision_pendiente BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT chk_pagos_monto CHECK (monto >= 0),
    CONSTRAINT chk_pagos_pasarela_no_vacia CHECK (btrim(pasarela) <> ''),
    CONSTRAINT chk_pagos_referencia_no_vacia CHECK (
        referencia_externa IS NULL OR btrim(referencia_externa) <> ''
    ),
    CONSTRAINT chk_pagos_estado CHECK (
        estado IN ('PENDIENTE', 'APROBADO', 'RECHAZADO', 'REEMBOLSADO')
    ),
    CONSTRAINT chk_pagos_gratuito_o_externo CHECK (
        (pasarela = 'sin_cobro' AND monto = 0 AND referencia_externa IS NULL)
        OR (pasarela <> 'sin_cobro' AND monto > 0)
    ),
    CONSTRAINT chk_pagos_resultado_pendiente CHECK (
        resultado_pendiente IS NULL
        OR (resultado_pendiente = 'APROBADO' AND estado = 'PENDIENTE' AND monto > 0)
    ),
    CONSTRAINT chk_pagos_emision_pendiente CHECK (
        NOT emision_pendiente OR estado IN ('APROBADO', 'REEMBOLSADO')
    )
);

-- Una reserva no puede tener simultáneamente más de un intento activo.
CREATE UNIQUE INDEX IF NOT EXISTS uq_pagos_reserva_activo
    ON public.pagos (reserva_id)
    WHERE estado IN ('PENDIENTE', 'APROBADO');

CREATE UNIQUE INDEX IF NOT EXISTS uq_pagos_pasarela_referencia
    ON public.pagos (pasarela, referencia_externa)
    WHERE referencia_externa IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_pagos_reserva
    ON public.pagos (reserva_id);

CREATE INDEX IF NOT EXISTS idx_pagos_aprobacion_pendiente
    ON public.pagos (creado_en, id)
    WHERE resultado_pendiente = 'APROBADO';

CREATE INDEX IF NOT EXISTS idx_pagos_emision_pendiente
    ON public.pagos (creado_en, id)
    WHERE emision_pendiente = TRUE AND estado = 'APROBADO';

ALTER TABLE public.pagos ENABLE ROW LEVEL SECURITY;
