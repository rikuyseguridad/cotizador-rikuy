# Cotizador RIKUY

Cotizador de instalaciones con precios de Todo Seguridad (todoseguridad.ar).
El catálogo (catalogo.json) se actualiza solo todos los días a las 8:00 con GitHub Actions.

## Archivos

- index.html: el cotizador.
- scripts/actualizar_catalogo.py: lee los productos, precios, stock y fotos de la tienda.
- .github/workflows/actualizar-catalogo.yml: ejecuta el script todos los días y guarda el resultado.

## Actualizar a mano

En GitHub: pestaña **Actions** → **Actualizar catálogo Todo Seguridad** → **Run workflow**.
