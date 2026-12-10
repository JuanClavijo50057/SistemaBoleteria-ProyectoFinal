"use strict";

// Captura el identificador y muestra lo que responde el servidor. No decide reglas de negocio.

const formularioPago = document.getElementById("formulario-pago");
const campoReserva = document.getElementById("reserva-id");
const botonPagar = document.getElementById("boton-pagar");
const detallePago = document.getElementById("detalle-pago");
const estadoPago = document.getElementById("estado-pago");
const totalPago = document.getElementById("total-pago");
const emisionPago = document.getElementById("emision-pago");
const mensajePago = document.getElementById("mensaje-pago");

const NOMBRES_ESTADO = {
  APROBADO: "Aprobado",
  PENDIENTE: "Pendiente",
  RECHAZADO: "Rechazado",
  REEMBOLSADO: "Reembolsado",
};
// Clase del aviso según el estado del pago.
const AVISO_ESTADO = { APROBADO: "exito", PENDIENTE: "nota", RECHAZADO: "error", REEMBOLSADO: "error" };
const formatoPesos = new Intl.NumberFormat("es-CO", {
  style: "currency",
  currency: "COP",
  maximumFractionDigits: 0,
});

const reservaInicial = new URLSearchParams(window.location.search).get("reservaId");
if (reservaInicial) campoReserva.value = reservaInicial;

function mostrarAviso(texto = "", clase = "nota") {
  mensajePago.textContent = texto;
  mensajePago.className = `aviso ${clase}`;
  mensajePago.hidden = !texto;
}

function describirEmision(emitidas, enviadas) {
  if (emitidas === true) {
    if (enviadas === true) return "Emitidas y enviadas";
    if (enviadas === false) return "Emitidas, no enviadas";
    return "Emitidas";
  }
  if (emitidas === false) return "No emitidas";
  return "Emisión no verificada";
}

// Las reglas llegan como texto; los errores de formato, como una lista.
function describirError(respuesta, detalle) {
  if (respuesta.status === 422 && Array.isArray(detalle)) {
    return "El identificador no es válido: revísalo y vuelve a intentarlo.";
  }
  return typeof detalle === "string" && detalle ? detalle : "No fue posible procesar el pago.";
}

function mostrarRespuesta(pago) {
  detallePago.hidden = false;
  estadoPago.textContent = NOMBRES_ESTADO[pago.estado] ?? pago.estado;
  estadoPago.className = `etiqueta etiqueta-${String(pago.estado).toLowerCase()}`;
  totalPago.textContent = Number.isInteger(pago.monto) ? formatoPesos.format(pago.monto) : "No disponible";
  // Las boletas solo se emiten cuando el pago queda aprobado.
  emisionPago.textContent =
    pago.estado === "APROBADO"
      ? describirEmision(pago.boletasEmitidas, pago.boletasEnviadas)
      : "Se emiten al aprobarse el pago";
  mostrarAviso(pago.mensaje ?? "El servidor no entregó un mensaje.", AVISO_ESTADO[pago.estado] ?? "nota");
}

formularioPago.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const reservaId = campoReserva.value.trim();
  if (!reservaId) {
    mostrarAviso("Escribe el identificador de tu reserva.", "error");
    campoReserva.focus();
    return;
  }

  botonPagar.disabled = true;
  detallePago.hidden = true;
  mostrarAviso("Procesando el pago…");
  try {
    const respuesta = await fetch(`/reservas/${encodeURIComponent(reservaId)}/pagos`, {
      method: "POST",
      headers: { Accept: "application/json" },
    });
    const cuerpo = await respuesta.json().catch(() => ({}));

    if (cuerpo.estado) {
      mostrarRespuesta(cuerpo);
      window.history.replaceState(null, "", `pago.html?reservaId=${encodeURIComponent(reservaId)}`);
    } else {
      mostrarAviso(describirError(respuesta, cuerpo.detail), "error");
    }

    // Aprobado o pendiente: no se ofrece otro intento sobre la misma reserva.
    const cerrado = respuesta.status === 202 || cuerpo.estado === "PENDIENTE" || cuerpo.estado === "APROBADO";
    botonPagar.disabled = cerrado;
    botonPagar.textContent = cuerpo.estado === "RECHAZADO" ? "Intentar de nuevo" : "Pagar reserva";
  } catch {
    mostrarAviso(
      "No se pudo confirmar la respuesta. No vuelvas a pagar hasta verificar el estado del intento.",
      "error",
    );
    botonPagar.disabled = true;
  }
});
