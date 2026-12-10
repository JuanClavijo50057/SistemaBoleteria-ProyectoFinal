"use strict";

const FILTROS = [["", "Todos"], ...Object.entries(NOMBRES_ESTADO)];

const contenedorFiltros = document.getElementById("filtros");
const lista = document.getElementById("lista-eventos");
const plantilla = document.getElementById("plantilla-evento");
const cargando = document.getElementById("cargando");
const vacio = document.getElementById("vacio");
const aviso = document.getElementById("aviso");

let eventos = [];
// El filtro viaja en la URL para conservarlo al recargar o volver atrás.
let filtro = new URLSearchParams(window.location.search).get("estado") ?? "";
if (!Object.hasOwn(NOMBRES_ESTADO, filtro)) {
  filtro = "";
}

// Al volver con "atrás" el navegador puede restaurar una lista desactualizada.
window.addEventListener("pageshow", (evento) => {
  if (evento.persisted) {
    cargarEventos();
  }
});

cargarEventos();

async function cargarEventos() {
  const { datos, error } = await solicitar(API_EVENTOS);
  cargando.hidden = true;
  mostrarAviso(aviso, error, "error");
  if (datos) {
    eventos = datos;
    pintar();
  }
}

function pintar() {
  contenedorFiltros.replaceChildren(...FILTROS.map(crearFiltro));
  const visibles = eventos.filter((evento) => !filtro || evento.estado === filtro);
  lista.replaceChildren(...visibles.map(crearTarjeta));
  vacio.hidden = visibles.length > 0;
  vacio.textContent = filtro
    ? `No hay eventos en estado ${NOMBRES_ESTADO[filtro]}.`
    : "Aún no hay eventos. Crea el primero con «Nuevo evento».";
}

function crearFiltro([estado, nombre]) {
  const boton = document.createElement("button");
  const contador = document.createElement("span");
  contador.className = "contador";
  contador.textContent = eventos.filter((evento) => !estado || evento.estado === estado).length;

  boton.type = "button";
  boton.className = "filtro";
  boton.setAttribute("aria-pressed", String(estado === filtro));
  boton.append(nombre, contador);
  boton.addEventListener("click", () => {
    filtro = estado;
    const consulta = estado ? `?estado=${estado}` : "";
    window.history.replaceState(null, "", `eventos.html${consulta}`);
    pintar();
    contenedorFiltros.querySelector('[aria-pressed="true"]').focus();
  });
  return boton;
}

function crearTarjeta(evento) {
  const tarjeta = plantilla.content.firstElementChild.cloneNode(true);
  pintarEstado(tarjeta.querySelector(".evento-estado"), evento.estado);
  tarjeta.querySelector(".evento-tipo").textContent = evento.tipo;
  tarjeta.querySelector(".evento-nombre").textContent = evento.nombre;
  tarjeta.querySelector(".evento-inicio").textContent =
    `${formatearFecha(evento.fecha)} · ${evento.horaInicio}`;
  tarjeta.querySelector(".evento-lugar").textContent = evento.lugar;

  const editable = evento.estado === "BORRADOR";
  const enlace = tarjeta.querySelector(".evento-abrir");
  enlace.href = `evento.html?id=${encodeURIComponent(evento.id)}`;
  enlace.textContent = editable ? "Editar" : "Ver";
  enlace.setAttribute("aria-label", `${enlace.textContent} ${evento.nombre}`);
  enlace.classList.toggle("boton-principal", editable);
  return tarjeta;
}
