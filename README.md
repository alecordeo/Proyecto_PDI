# Penumbra — diagnóstico de iluminación urbana

Front + backend en un solo proyecto. Reúne los 3 scripts y el notebook (`originales/`).

## Ejecutar
```bash
pip install -r requirements.txt
python app.py
```
Abre http://127.0.0.1:5050, sube una foto (o usa "escena de ejemplo").

## Estructura
- `procesamiento.py` — lógica de PDI (script1, script2, script3 y pipeline del notebook como funciones).
- `app.py` — servidor Flask: sirve el front y expone `/api/luminancia`, `/api/mapa-calor`, `/api/luminarias`, `/api/pipeline`.
- `static/` — front (`index.html`, `styles.css`, `app.js`).
- `originales/` — tus archivos sin modificar.

## Diseño
Frames: Escritorio 1440 (barra lateral 320 + contenido) y Móvil 390 (todo en una columna).
Colores: Noche #1B2142 · Fondo #E9ECF2 · Superficie #F8F9FC · Tinta #161A2E · Ámbar #F0A202 · Alerta #A8281F · Correcto #1D7348.
Tipografías: Bricolage Grotesque 800 (títulos) e Instrument Sans 400/600 (texto).
Componentes: zona de carga, medidor de luminancia (barra con marcas de media y umbral), pestañas, slider con valor, tarjeta de cifra, figura con pie.
