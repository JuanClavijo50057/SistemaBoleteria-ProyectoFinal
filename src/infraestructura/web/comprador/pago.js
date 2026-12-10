const formularioPago = document.getElementById("formulario-pago");
const campoReserva = document.getElementById("reserva-id");
const botonPagar = document.getElementById("boton-pagar");
const detallePago = document.getElementById("detalle-pago");
const estadoPago = document.getElementById("estado-pago");
const totalPago = document.getElementById("total-pago");
const emisionPago = document.getElementById("emision-pago");
const mensajePago = document.getElementById("mensaje-pago");

const reservaInicial = new URLSearchParams(window.location.search).get("reservaId");
if (reservaInicial) campoReserva.value = reservaInicial;

function mostrarRespuesta(pago) {
  detallePago.hidden = false;
  estadoPago.textContent = pago.estado ?? "Desconocido";
  totalPago.textContent = Number.isInteger(pago.monto)
    ? new Intl.NumberFormat("es-CO", { style: "currency", currency: "COP", maximumFractionDigits: 0 }).format(pago.monto)
    : "No disponible";

  if (pago.boletasEmitidas === true) {
    if (pago.boletasEnviadas === true) emisionPago.textContent = "Emitidas y enviadas";
    else if (pago.boletasEnviadas === false) emisionPago.textContent = "Emitidas, no enviadas";
    else emisionPago.textContent = "Emitidas";
  } else if (pago.boletasEmitidas === false) emisionPago.textContent = "No emitidas";
  else emisionPago.textContent = "Emisión no verificada";

  mensajePago.textContent = pago.mensaje ?? "El servidor no entregó un mensaje.";
}

formularioPago.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const reservaId = campoReserva.value.trim();
  if (!reservaId) return;

  botonPagar.disabled = true;
  mensajePago.textContent = "Verificando la reserva…";
  try {
    const respuesta = await fetch(`/reservas/${encodeURIComponent(reservaId)}/pagos`, {
      method: "POST",
      headers: { Accept: "application/json" },
    });
    const cuerpo = await respuesta.json().catch(() => ({}));

    if (cuerpo.estado) mostrarRespuesta(cuerpo);
    else mensajePago.textContent = cuerpo.detail ?? "No fue posible procesar el pago.";

    if (respuesta.status === 202 || cuerpo.estado === "PENDIENTE" || cuerpo.estado === "APROBADO") {
      botonPagar.disabled = true;
    } else {
      botonPagar.disabled = false;
    }
  } catch {
    mensajePago.textContent = "No se pudo confirmar la respuesta. No vuelvas a cobrar hasta verificar el estado del intento.";
    botonPagar.disabled = true;
  }
});
