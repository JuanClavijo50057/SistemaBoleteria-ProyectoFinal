"use strict";

const API = "/admin/eventos";
const CAMPOS = ["tipo", "nombre", "fecha", "horaInicio", "lugar"];

const formularioRecuperar = document.getElementById("formulario-recuperar");
const formulario = document.getElementById("formulario-evento");
const botonGuardar = document.getElementById("boton-guardar");
const botonNuevo = document.getElementById("boton-nuevo");
const titulo = document.getElementById("titulo-formulario");
const mensaje = document.getElementById("mensaje");
const detalle = document.getElementById("detalle");
const enlaceLocalidades = document.getElementById("enlace-localidades");
const botonPublicar = document.getElementById("boton-publicar");

// Identificador del evento en edición; null mientras se registra uno nuevo.
let idEvento = null;

formularioRecuperar.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const id = formularioRecuperar.elements.id.value.trim();
  if (!id) {
    mostrarMensaje("Escriba el identificador del evento.", "error");
    return;
  }

  // Si la consulta falla no se debe seguir editando el evento anterior.
  reiniciar();
  const recuperado = await solicitar(`${API}/${encodeURIComponent(id)}`);
  if (recuperado) {
    cargar(recuperado);
    mostrarMensaje("Evento recuperado.", "exito");
  }
});

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const editando = idEvento !== null;
  const ruta = editando ? `${API}/${encodeURIComponent(idEvento)}` : API;
  const datos = Object.fromEntries(CAMPOS.map((campo) => [campo, formulario.elements[campo].value]));

  botonGuardar.disabled = true;
  const guardado = await solicitar(ruta, {
    method: editando ? "PUT" : "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
  botonGuardar.disabled = false;

  if (guardado) {
    cargar(guardado);
    mostrarMensaje(editando ? "Cambios guardados." : "Evento registrado.", "exito");
  }
});

botonNuevo.addEventListener("click", () => {
  formulario.reset();
  reiniciar();
  mostrarMensaje("Aún no hay operaciones.", "");
});

botonPublicar.addEventListener("click", async () => {
  botonPublicar.disabled = true;
  const publicado = await solicitar(`${API}/${encodeURIComponent(idEvento)}/publicar`, {
    method: "POST",
  });
  botonPublicar.disabled = false;

  if (publicado) {
    cargar(publicado);
    mostrarMensaje("Evento publicado.", "exito");
  }
});

// Devuelve el evento recibido, o null después de comunicar el rechazo.
async function solicitar(ruta, opciones) {
  try {
    const respuesta = await fetch(ruta, opciones);
    const cuerpo = await respuesta.json();
    if (respuesta.ok) {
      return cuerpo;
    }
    mostrarMensaje(`Operación rechazada: ${describirError(cuerpo.detail)}`, "error");
  } catch {
    mostrarMensaje("No fue posible comunicarse con el servidor.", "error");
  }
  return null;
}

// Las reglas llegan como texto; los errores de formato, como una lista por campo.
function describirError(detalleError) {
  if (!Array.isArray(detalleError)) {
    return detalleError;
  }
  return detalleError
    .map((error) => `${error.loc[error.loc.length - 1]}: ${error.msg.replace("Value error, ", "")}`)
    .join(" ");
}

function cargar(datos) {
  idEvento = datos.id;
  titulo.textContent = "Editar evento";
  botonGuardar.textContent = "Guardar cambios";
  for (const campo of CAMPOS) {
    formulario.elements[campo].value = datos[campo];
  }
  for (const campo of ["id", "estado", ...CAMPOS]) {
    document.getElementById(`detalle-${campo}`).textContent = datos[campo];
  }
  detalle.hidden = false;
  enlaceLocalidades.href = `localidades.html?evento=${encodeURIComponent(datos.id)}`;
  enlaceLocalidades.hidden = false;
  botonPublicar.hidden = false;
}

function reiniciar() {
  idEvento = null;
  titulo.textContent = "Registrar evento";
  botonGuardar.textContent = "Registrar";
  detalle.hidden = true;
  enlaceLocalidades.hidden = true;
  botonPublicar.hidden = true;
}

function mostrarMensaje(texto, clase) {
  mensaje.textContent = texto;
  mensaje.className = clase;
}
