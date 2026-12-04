/* ==========================================================================
   TENA QUERIDO · carrera nocturna · DATOS EDITABLES
   --------------------------------------------------------------------------
   Este es el archivo que más vas a tocar. Cambia los valores entre comillas,
   guarda y recarga la página.
   ========================================================================== */
window.EVENTO = {
  // Nombre corto, para el mensaje "¡Hoy se corre ...!" de la cuenta regresiva
  nombre: 'Tena Querido',

  // Fecha y hora de la salida (hora de Ecuador, -05:00). Vacía mientras no se confirme.
  // Ejemplo: '2027-11-19T19:00:00-05:00'. La cuenta regresiva se agrega cuando haya fecha.
  inicio: '',

  // Enlace de inscripción (el que les dé la empresa de cronometraje).
  // Mientras esté vacío, los botones dicen "Inscripciones pronto".
  inscripcion: '',

  // Categoría infantil. false = oculta hasta que se confirmen las edades.
  infantil: false,

  // Edad mínima de 10 años (nota bajo las categorías). true cuando se confirme.
  edadMinima: false
};
