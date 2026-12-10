"use strict";

const CAMPOS = ["tipo", "nombre", "fecha", "horaInicio", "lugar"];

const formulario = document.getElementById("formulario-evento");
const camposEvento = document.getElementById("campos-evento");
const botonGuardar = document.getElementById("guardar-evento");
const avisoPagina = document.getElementById("aviso-pagina");
const avisoEvento = document.getElementById("aviso-evento");

const formularioLocalidad = document.getElementById("formulario-localidad");
const tituloLocalidad = document.getElementById("titulo-localidad");
const botonLocalidad = document.getElementById("guardar-localidad");
const botonCancelar = document.getElementById("cancelar-localidad");
const listaLocalidades = document.getElementById("lista-localidades");
const plantillaLocalidad = document.getElementById("plantilla-localidad");
const avisoLocalidades = document.getElementById("aviso-localidades");

const botonPublicar = document.getElementById("publicar");
const avisoPublicar = document.getElementById("aviso-publicar");

// Último estado recibido del servidor; null mientras se crea un evento.
let eventoActual = null;
// Identificador de la localidad en edición; null mientras se agrega una nueva.
let idLocalidad = null;

formulario.addEventListener("submit", guardarEvento);
formulario.addEventListener("input", actualizarPublicar);
formularioLocalidad.addEventListener("submit", guardarLocalidad);
botonCancelar.addEventListener("click", () => {
  reiniciarLocalidad();
  mostrarAviso(avisoLocalidades);
});
botonPublicar.addEventListener("click", publicar);

iniciar();

async function iniciar() {
  const id = (new URLSearchParams(window.location.search).get("id") ?? "").trim();
  if (!id) {
    mostrarNuevo();
    return;
  }

  const { datos, error } = await solicitar(rutaEvento(id));
  if (error) {
    document.getElementById("titulo").textContent = "Evento no disponible";
    mostrarAviso(avisoPagina, error, "error");
    return;
  }
  mostrarEvento(datos);
  await cargarLocalidades();
}

function mostrarNuevo() {
  document.getElementById("titulo").textContent = "Nuevo evento";
  document.getElementById("menu-nuevo").setAttribute("aria-current", "page");
  document.getElementById("localidades-pendientes").hidden = false;
  document.getElementById("contenido").hidden = false;
}

function mostrarEvento(datos) {
  eventoActual = datos;
  const editable = datos.estado === "BORRADOR";

  document.title = `Organizador: ${datos.nombre}`;
  document.getElementById("titulo").textContent = datos.nombre;
  const estado = document.getElementById("estado");
  pintarEstado(estado, datos.estado);
  estado.hidden = false;
  const identificador = document.getElementById("identificador");
  identificador.textContent = `Identificador: ${datos.id}`;
  identificador.hidden = false;
  document.getElementById("menu-nuevo").removeAttribute("aria-current");

  for (const campo of CAMPOS) {
    formulario.elements[campo].value = datos[campo];
  }
  camposEvento.disabled = !editable;
  botonGuardar.textContent = "Guardar cambios";
  botonGuardar.hidden = !editable;

  document.getElementById("solo-lectura").hidden = editable;
  document.getElementById("localidades-pendientes").hidden = true;
  document.getElementById("bloque-localidades").hidden = false;
  formularioLocalidad.hidden = !editable;
  document.getElementById("bloque-publicar").hidden = !editable;
  document.getElementById("contenido").hidden = false;
  actualizarPublicar();
}

// Publicar con cambios sin guardar publicaría los datos anteriores.
function actualizarPublicar() {
  const pendientes =
    eventoActual !== null &&
    CAMPOS.some((campo) => formulario.elements[campo].value !== eventoActual[campo]);
  botonPublicar.disabled = pendientes;
  document.getElementById("cambios-pendientes").hidden = !pendientes;
}

async function guardarEvento(envio) {
  envio.preventDefault();
  const nuevo = eventoActual === null;
  const datos = Object.fromEntries(CAMPOS.map((campo) => [campo, formulario.elements[campo].value]));
  mostrarAviso(avisoPagina);
  mostrarAviso(avisoPublicar);

  botonGuardar.disabled = true;
  const { datos: guardado, error } = nuevo
    ? await enviar(API_EVENTOS, "POST", datos)
    : await enviar(rutaEvento(eventoActual.id), "PUT", datos);
  botonGuardar.disabled = false;

  if (error) {
    mostrarAviso(avisoEvento, error, "error");
    return;
  }

  mostrarEvento(guardado);
  if (nuevo) {
    // La URL pasa a la del evento creado: recargar no lo duplica.
    window.history.replaceState(null, "", `evento.html?id=${encodeURIComponent(guardado.id)}`);
    mostrarAviso(avisoEvento, "Evento creado. Ahora agrega sus localidades.");
    await cargarLocalidades();
  } else {
    mostrarAviso(avisoEvento, "Cambios guardados.");
  }
}

// Devuelve false si no fue posible consultar la lista.
async function cargarLocalidades() {
  const { datos, error } = await solicitar(`${rutaEvento(eventoActual.id)}/localidades`);
  if (error) {
    mostrarAviso(avisoLocalidades, error, "error");
    return false;
  }
  listaLocalidades.replaceChildren(...datos.map(crearLocalidad));
  document.getElementById("sin-localidades").hidden = datos.length > 0;
  return true;
}

function crearLocalidad(localidad) {
  const elemento = plantillaLocalidad.content.firstElementChild.cloneNode(true);
  elemento.querySelector(".localidad-nombre").textContent = localidad.nombre;
  elemento.querySelector(".localidad-aforo").textContent =
    `Aforo: ${formatoNumero.format(localidad.aforo)}`;
  elemento.querySelector(".localidad-precio").textContent =
    `Precio: ${formatoNumero.format(localidad.precio)} COP`;

  if (eventoActual.estado !== "BORRADOR") {
    elemento.querySelector(".localidad-acciones").remove();
    return elemento;
  }
  elemento
    .querySelector(".boton-modificar")
    .addEventListener("click", () => editarLocalidad(localidad));
  elemento
    .querySelector(".boton-eliminar")
    .addEventListener("click", (clic) => eliminarLocalidad(localidad, clic.currentTarget));
  return elemento;
}

function editarLocalidad(localidad) {
  idLocalidad = localidad.id;
  tituloLocalidad.textContent = `Modificar localidad «${localidad.nombre}»`;
  botonLocalidad.textContent = "Guardar cambios";
  botonCancelar.hidden = false;
  mostrarAviso(avisoLocalidades);
  for (const campo of ["nombre", "aforo", "precio"]) {
    formularioLocalidad.elements[campo].value = localidad[campo];
  }
  formularioLocalidad.elements.nombre.focus();
}

function reiniciarLocalidad() {
  idLocalidad = null;
  formularioLocalidad.reset();
  tituloLocalidad.textContent = "Agregar localidad";
  botonLocalidad.textContent = "Agregar";
  botonCancelar.hidden = true;
}

async function guardarLocalidad(envio) {
  envio.preventDefault();
  const editando = idLocalidad !== null;
  const base = `${rutaEvento(eventoActual.id)}/localidades`;
  const ruta = editando ? `${base}/${encodeURIComponent(idLocalidad)}` : base;
  const { nombre, aforo, precio } = formularioLocalidad.elements;
  mostrarAviso(avisoPublicar);

  botonLocalidad.disabled = true;
  const { error } = await enviar(ruta, editando ? "PUT" : "POST", {
    nombre: nombre.value,
    aforo: numeroOTexto(aforo.value),
    precio: numeroOTexto(precio.value),
  });
  botonLocalidad.disabled = false;

  if (error) {
    mostrarAviso(avisoLocalidades, error, "error");
    return;
  }
  reiniciarLocalidad();
  if (await cargarLocalidades()) {
    mostrarAviso(avisoLocalidades, editando ? "Cambios guardados." : "Localidad agregada.");
  }
}

async function eliminarLocalidad(localidad, boton) {
  const aceptado = await confirmar(
    "Eliminar localidad",
    `Se eliminará «${localidad.nombre}» de este evento.`,
    "Eliminar",
  );
  if (!aceptado) {
    return;
  }

  boton.disabled = true;
  const ruta = `${rutaEvento(eventoActual.id)}/localidades/${encodeURIComponent(localidad.id)}`;
  const { error } = await solicitar(ruta, { method: "DELETE" });
  boton.disabled = false;

  if (error) {
    mostrarAviso(avisoLocalidades, error, "error");
    return;
  }
  if (idLocalidad === localidad.id) {
    reiniciarLocalidad();
  }
  mostrarAviso(avisoPublicar);
  if (await cargarLocalidades()) {
    mostrarAviso(avisoLocalidades, "Localidad eliminada.");
  }
}

async function publicar() {
  const aceptado = await confirmar(
    "Publicar evento",
    `«${eventoActual.nombre}» quedará publicado. Después no se podrán cambiar sus datos ni sus localidades.`,
    "Publicar",
  );
  if (!aceptado) {
    return;
  }

  botonPublicar.disabled = true;
  const { datos, error } = await solicitar(`${rutaEvento(eventoActual.id)}/publicar`, {
    method: "POST",
  });
  botonPublicar.disabled = false;

  if (error) {
    mostrarAviso(avisoPublicar, error, "error");
    return;
  }
  reiniciarLocalidad();
  mostrarAviso(avisoEvento);
  mostrarAviso(avisoLocalidades);
  mostrarEvento(datos);
  await cargarLocalidades();
  mostrarAviso(avisoPagina, "Evento publicado.");
  window.scrollTo({ top: 0 });
}

function confirmar(titulo, texto, accion) {
  const dialogo = document.getElementById("dialogo");
  document.getElementById("dialogo-titulo").textContent = titulo;
  document.getElementById("dialogo-texto").textContent = texto;
  document.getElementById("dialogo-aceptar").textContent = accion;
  dialogo.returnValue = "";
  dialogo.showModal();
  return new Promise((resolver) => {
    dialogo.addEventListener("close", () => resolver(dialogo.returnValue === "aceptar"), {
      once: true,
    });
  });
}

// Solo los enteros exactos viajan como número; lo demás lo rechaza el servidor.
function numeroOTexto(texto) {
  const limpio = texto.trim();
  const numero = Number(limpio);
  return /^-?\d+$/.test(limpio) && Number.isSafeInteger(numero) ? numero : texto;
}
