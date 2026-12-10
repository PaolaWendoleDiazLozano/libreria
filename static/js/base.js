// static/js/base.js
console.log("¡JavaScript cargado!");

document.getElementById("anio").textContent = new Date().getFullYear();

//RETO 3.5
const rutaActual = window.location.pathname;
const enlaces = document.querySelectorAll(".navbar .nav-link");

enlaces.forEach((enlace) => {
  const href = enlace.getAttribute("href");
  if (!href || href === "#") {
    return;
  }

  const rutaEnlace = new URL(href, window.location.origin).pathname;
  if (rutaEnlace === rutaActual) {
    enlace.classList.add("active");
    enlace.setAttribute("aria-current", "page");
  }
});