# Scraper de URLs para Catena Zapata (o cualquier sitio)

Este proyecto permite rastrear y listar todas las URLs de un sitio web, guardando el resultado en un archivo `urls.csv` usando Docker.

## Uso rápido

1. **Construir la imagen Docker:**

   ```bash
   docker build -t scraper .
   ```

2. **Ejecutar el contenedor (usando la URL por defecto):**

   ```bash
   docker run --rm -v "$PWD":/app scraper
   ```
   El archivo `urls.csv` aparecerá en tu directorio actual.

3. **Ejecutar el contenedor con una URL personalizada:**

   ```bash
   docker run --rm -v "$PWD":/app -e BASE_URL="https://ejemplo.com" scraper
   ```
   Cambia `https://ejemplo.com` por la URL que desees rastrear.

## Detalles técnicos
- El script utiliza Python, Requests y BeautifulSoup4.
- El User-Agent simula un navegador moderno para evitar bloqueos.
- El resultado se guarda en `urls.csv` con una columna `url`.

## Requisitos
- Docker

---

Cualquier duda o mejora, ¡bienvenido el feedback!
