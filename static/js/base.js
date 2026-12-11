// static/js/base.js
console.log("¡JavaScript cargado!");

document.addEventListener("DOMContentLoaded", () => {
  const anioEl = document.getElementById("anio");
  if (anioEl) {
    anioEl.textContent = new Date().getFullYear();
  }

  // RETO 3.5: enlace activo en la barra de navegación
  const rutaActual = window.location.pathname;
  const enlaces = document.querySelectorAll(".navbar .nav-link");

  enlaces.forEach((enlace) => {
    enlace.classList.remove("active");
    enlace.removeAttribute("aria-current");

    const href = enlace.getAttribute("href");
    if (!href || href === "#" || href.startsWith("#")) {
      return;
    }

    const rutaEnlace = new URL(href, window.location.origin).pathname;
    if (rutaEnlace === rutaActual) {
      enlace.classList.add("active");
      enlace.setAttribute("aria-current", "page");
    }
  });
});