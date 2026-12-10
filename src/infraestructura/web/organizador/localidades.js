"use strict";

const idEvento = (new URLSearchParams(window.location.search).get("evento") ?? "").trim();
const API_EVENTO = `/admin/eventos/${encodeURIComponent(idEvento)}`;
const API = `${API_EVENTO}/localidades`;
const formatoNumero = new Intl.NumberFormat("es-CO");

const formulario = document.getElementById("formulario-localidad");
const titulo = document.getElementById("titulo-formulario");
const botonGuardar = document.getElementById("boton-guardar");
const botonCancelar = document.getElementById("boton-cancelar");
const lista = document.getElementById("lista-localidades");
const plantilla = document.getElementById("plantilla-localidad");
const sinLocalidades = document.getElementById("sin-localidades");
const mensaje = document.getElementById("mensaje");

// Identificador de la localidad en edición; null mientras se agrega una nueva.
let idLocalidad = null;

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const editando = idLocalidad !== null;
  const ruta = editando ? `${API}/${encodeURIComponent(idLocalidad)}` : API;
  const datos = {
    nombre: formulario.elements.nombre.value,
    aforo: numeroOTexto(formulario.elements.aforo.value),
    precio: numeroOTexto(formulario.elements.precio.value),
  };

  botonGuardar.disabled = true;
  const guardada = await solicitar(ruta, {
    method: editando ? "PUT" : "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
  botonGuardar.disabled = false;

  if (guardada) {
    reiniciar();
    if (await cargarLocalidades()) {
      mostrarMensaje(editando ? "Cambios guardados." : "Localidad agregada.", "exito");
    }
  }
});

botonCancelar.addEventListener("click", () => {
  reiniciar();
  mostrarMensaje("Aún no hay operaciones.", "");
});

iniciar();

async function iniciar() {
  if (!idEvento) {
    mostrarMensaje("Abra las localidades desde un evento recuperado.", "error");
    botonGuardar.disabled = true;
    return;
  }

  const evento = await solicitar(API_EVENTO);
  if (!evento) {
    botonGuardar.disabled = true;
    return;
  }
  document.getElementById("evento-nombre").textContent = evento.nombre;
  document.getElementById("evento-estado").textContent = evento.estado;
  document.getElementById("detalle-evento").hidden = false;
  await cargarLocalidades();
}

// Devuelve false si no fue posible consultar la lista.
async function cargarLocalidades() {
  const localidades = await solicitar(API);
  if (!localidades) {
    return false;
  }
  lista.replaceChildren(...localidades.map(crearElemento));
  sinLocalidades.hidden = localidades.length > 0;
  return true;
}

function crearElemento(localidad) {
  const elemento = plantilla.content.firstElementChild.cloneNode(true);
  elemento.querySelector(".localidad-nombre").textContent = localidad.nombre;
  elemento.querySelector(".localidad-aforo").textContent =
    `Aforo: ${formatoNumero.format(localidad.aforo)}`;
  elemento.querySelector(".localidad-precio").textContent =
    `Precio: ${formatoNumero.format(localidad.precio)} COP`;
  elemento.querySelector(".boton-modificar").addEventListener("click", () => editar(localidad));
  elemento
    .querySelector(".boton-eliminar")
    .addEventListener("click", (evento) => eliminar(localidad, evento.currentTarget));
  return elemento;
}

function editar(localidad) {
  idLocalidad = localidad.id;
  titulo.textContent = "Modificar localidad";
  botonGuardar.textContent = "Guardar cambios";
  for (const campo of ["nombre", "aforo", "precio"]) {
    formulario.elements[campo].value = localidad[campo];
  }
  formulario.elements.nombre.focus();
}

async function eliminar(localidad, boton) {
  boton.disabled = true;
  const eliminada = await solicitar(`${API}/${encodeURIComponent(localidad.id)}`, {
    method: "DELETE",
  });
  boton.disabled = false;

  if (eliminada) {
    if (idLocalidad === localidad.id) {
      reiniciar();
    }
    if (await cargarLocalidades()) {
      mostrarMensaje("Localidad eliminada.", "exito");
    }
  }
}

// Solo los enteros exactos viajan como número; lo demás lo rechaza el servidor.
function numeroOTexto(texto) {
  const limpio = texto.trim();
  const numero = Number(limpio);
  return /^-?\d+$/.test(limpio) && Number.isSafeInteger(numero) ? numero : texto;
}

// Devuelve el cuerpo recibido (true si no hay cuerpo), o null después de comunicar el rechazo.
async function solicitar(ruta, opciones) {
  try {
    const respuesta = await fetch(ruta, opciones);
    if (respuesta.status === 204) {
      return true;
    }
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

function reiniciar() {
  idLocalidad = null;
  formulario.reset();
  titulo.textContent = "Agregar localidad";
  botonGuardar.textContent = "Agregar";
}

function mostrarMensaje(texto, clase) {
  mensaje.textContent = texto;
  mensaje.className = clase;
}
