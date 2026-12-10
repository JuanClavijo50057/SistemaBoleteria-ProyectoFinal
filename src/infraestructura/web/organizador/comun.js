"use strict";

// Utilidades compartidas por las pantallas del organizador. No deciden reglas de negocio.

const API_EVENTOS = "/admin/eventos";
const NOMBRES_ESTADO = {
  BORRADOR: "Borrador",
  PUBLICADO: "Publicado",
  CANCELADO: "Cancelado",
  FINALIZADO: "Finalizado",
};

const formatoNumero = new Intl.NumberFormat("es-CO");
const formatoFecha = new Intl.DateTimeFormat("es-CO", {
  weekday: "short",
  day: "numeric",
  month: "short",
  year: "numeric",
  timeZone: "UTC",
});

// Devuelve { datos } si el servidor acepta (true si no hay cuerpo) o { error } con el motivo.
async function solicitar(ruta, opciones) {
  try {
    const respuesta = await fetch(ruta, opciones);
    if (respuesta.status === 204) {
      return { datos: true };
    }
    const cuerpo = await respuesta.json();
    if (respuesta.ok) {
      return { datos: cuerpo };
    }
    return { error: `Operación rechazada: ${describirError(cuerpo.detail)}` };
  } catch {
    return { error: "No fue posible comunicarse con el servidor." };
  }
}

function enviar(ruta, metodo, datos) {
  return solicitar(ruta, {
    method: metodo,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
}

// Nombre que ve el organizador para cada campo que puede llegar en un error de formato.
const ETIQUETAS_CAMPO = {
  tipo: "Tipo",
  nombre: "Nombre",
  fecha: "Fecha",
  horaInicio: "Hora de inicio",
  lugar: "Lugar",
  aforo: "Aforo",
  precio: "Precio",
};

// Las reglas llegan como texto; los errores de formato, como una lista por campo.
function describirError(detalleError) {
  if (!Array.isArray(detalleError)) {
    return detalleError;
  }
  return detalleError
    .map((error) => {
      const campo = error.loc[error.loc.length - 1];
      return `${ETIQUETAS_CAMPO[campo] ?? campo}: ${error.msg.replace("Value error, ", "")}`;
    })
    .join(" ");
}

function rutaEvento(id) {
  return `${API_EVENTOS}/${encodeURIComponent(id)}`;
}

// La fecha llega como AAAA-MM-DD y se muestra sin convertir de zona horaria.
function formatearFecha(texto) {
  return formatoFecha.format(new Date(`${texto}T00:00:00Z`));
}

function pintarEstado(elemento, estado) {
  elemento.textContent = NOMBRES_ESTADO[estado] ?? estado;
  elemento.className = `etiqueta etiqueta-${estado.toLowerCase()}`;
}

// Sin texto, el aviso se oculta.
function mostrarAviso(elemento, texto = "", clase = "exito") {
  elemento.textContent = texto;
  elemento.className = `aviso ${clase}`;
  elemento.hidden = !texto;
}
