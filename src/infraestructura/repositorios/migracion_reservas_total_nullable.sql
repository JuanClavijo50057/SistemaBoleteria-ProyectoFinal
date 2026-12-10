-- Migración no destructiva para bases donde reservas ya existía con total NOT NULL.
-- No convierte los valores 0 existentes: solo permite NULL para tarifas aún no calculadas.
ALTER TABLE public.reservas
    ALTER COLUMN total DROP NOT NULL;
