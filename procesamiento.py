"""Núcleo de procesamiento: scripts 1-3 y pipeline del notebook, como funciones."""
import base64
import cv2
import numpy as np

MAX_LADO = 1400


def decodificar(datos):
    img = cv2.imdecode(np.frombuffer(datos, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("No se pudo leer la imagen. Usa JPG, PNG o BMP.")
    h, w = img.shape[:2]
    if max(h, w) > MAX_LADO:
        f = MAX_LADO / max(h, w)
        img = cv2.resize(img, (int(w * f), int(h * f)), interpolation=cv2.INTER_AREA)
    return img


def uri(img, ext=".png"):
    ok, buf = cv2.imencode(ext, img)
    mime = "image/png" if ext == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(buf).decode()


def a_gris(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


# ---------- Script 1: luminancia ----------
def luminancia(img, umbral=60):
    gris = a_gris(img)
    lum = float(np.mean(gris))
    h8, _ = np.histogram(gris, bins=8, range=(0, 256))
    h32, _ = np.histogram(gris, bins=32, range=(0, 256))
    return {
        "alto": gris.shape[0], "ancho": gris.shape[1],
        "luminancia": round(lum, 2), "umbral": umbral,
        "pct_oscuros": round(float(np.sum(gris < 64) / gris.size * 100), 2),
        "hist8": h8.tolist(), "hist32": h32.tolist(),
        "mal_iluminada": lum < umbral,
        "clasificacion": "MAL ILUMINADA" if lum < umbral else "BIEN ILUMINADA",
    }


# ---------- Script 2: mapa de calor ----------
def mapa_calor(img, bloque=25, umbral=60):
    gris = a_gris(img)
    h, w = gris.shape
    filas, cols = max(1, h // bloque), max(1, w // bloque)
    rec = cv2.resize(gris, (cols * bloque, filas * bloque))
    mapa = rec.reshape(filas, bloque, cols, bloque).mean(axis=(1, 3))
    total = filas * cols
    oscuros = int(np.sum(mapa < umbral))
    celda = max(2, 900 // cols)
    calor = cv2.applyColorMap(np.clip(mapa, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)
    calor = cv2.resize(calor, (cols * celda, filas * celda), interpolation=cv2.INTER_NEAREST)
    sobre = cv2.addWeighted(img, 0.5, cv2.resize(calor, (w, h), interpolation=cv2.INTER_NEAREST), 0.5, 0)
    return {
        "filas": filas, "cols": cols, "total": total, "oscuros": oscuros,
        "pct_deficit": round(oscuros / total * 100, 1),
        "media": round(float(mapa.mean()), 2),
        "mapa": uri(calor), "superpuesto": uri(sobre, ".jpg"),
    }


# ---------- Script 3: detección de luminarias ----------
def luminarias(img, umbral=150, area_min=100):
    gris = a_gris(img)
    _, binaria = cv2.threshold(gris, umbral, 255, cv2.THRESH_BINARY)
    contornos, _ = cv2.findContours(binaria, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    dib, lista = img.copy(), []
    for c in sorted(contornos, key=cv2.contourArea, reverse=True):
        area = cv2.contourArea(c)
        if area > area_min:
            x, y, w, h = cv2.boundingRect(c)
            lista.append({"n": len(lista) + 1, "x": x, "y": y, "w": w, "h": h, "area": int(area)})
            cv2.rectangle(dib, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(dib, str(len(lista)), (x, max(14, y - 5)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
    return {"detectadas": len(lista), "candidatas": len(contornos), "lista": lista[:60],
            "binaria": uri(binaria), "dibujo": uri(dib, ".jpg")}


# ---------- Notebook: pipeline PDI completo ----------
def _kapur(hist, total):
    mejor, u = -1, 127
    for t in range(1, 256):
        c1, c2 = hist[:t].astype(float), hist[t:].astype(float)
        if c1.sum() == 0 or c2.sum() == 0:
            continue
        p1, p2 = c1 / c1.sum(), c2 / c2.sum()
        e = -np.sum(p1 * np.log(p1 + 1e-10)) - np.sum(p2 * np.log(p2 + 1e-10))
        if e > mejor:
            mejor, u = e, t
    return u


def pipeline(img, caso="auto"):
    g = a_gris(img)
    total = g.size
    media, desv = float(g.mean()), float(g.std())
    if caso == "auto":
        caso = "sin" if media < 25 else "mucha" if media > 85 else "poca"
    hist, _ = np.histogram(g.flatten(), 256, [0, 256])
    cdf = hist.cumsum()
    cdfn = cdf * (255 / cdf[-1])
    q = hist / total + 1e-10
    q /= q.sum()
    entropia = float(-np.sum(q * np.log(q)))

    if caso == "mucha":
        tec, seg_n = "Función potencia (γ = 1.5)", "Otsu"
        prep = np.clip(255.0 * (g / 255.0) ** 1.5, 0, 255).astype(np.uint8)
    elif caso == "poca":
        tec, seg_n = "Ecualización Rayleigh (α = 50)", "Entropía de Kapur"
        tabla = 50 * np.sqrt(np.maximum(0.0, -2.0 * np.log(1.0 - (cdfn / 256.0) + 1e-10)))
        prep = np.clip(tabla[g], 0, 255).astype(np.uint8)
    else:
        tec, seg_n = "Transformación logarítmica", "Otsu"
        c = 255.0 / np.log(1.0 + max(1, int(g.max())))
        prep = np.clip(c * np.log(1.0 + g.astype(np.float64)), 0, 255).astype(np.uint8)

    pb = cv2.GaussianBlur(prep, (5, 5), 0)
    if caso == "poca":
        hpb, _ = np.histogram(pb.flatten(), 256, [0, 256])
        u = _kapur(hpb, total)
        seg = (pb > u).astype(np.uint8) * 255
        sx, sy = cv2.Sobel(pb, cv2.CV_64F, 1, 0, ksize=3), cv2.Sobel(pb, cv2.CV_64F, 0, 1, ksize=3)
        mag = cv2.magnitude(sx, sy)
        bordes_n, mascara = "Sobel", mag > 0
        vis = cv2.normalize(mag, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    else:
        _, seg = cv2.threshold(pb, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        lo, hi = (80, 180) if caso == "mucha" else (30, 100)
        vis = cv2.Canny(pb, lo, hi)
        bordes_n, mascara = f"Canny ({lo}, {hi})", vis > 0

    pct_luz = float(np.sum(seg == 255) / total * 100)
    regiones = cv2.connectedComponentsWithStats((seg > 0).astype(np.uint8))[0] - 1
    dens = float(np.sum(mascara) / total * 100)
    cont, _ = cv2.findContours(mascara.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if media < 25 or pct_luz < 5:
        clas = "Sin iluminación (oscuridad total)"
    elif media > 85 or pct_luz > 25:
        clas = "Mucha iluminación"
    else:
        clas = "Poca iluminación (alumbrado focal)"
    return {
        "caso": caso, "clasificacion": clas, "hist": hist.tolist(),
        "pasos": [
            {"t": "Original en grises", "d": "Punto de partida", "img": uri(g)},
            {"t": "Preprocesamiento", "d": tec, "img": uri(prep)},
            {"t": "Filtro paso bajas", "d": "Gaussiano 5×5", "img": uri(pb)},
            {"t": "Segmentación", "d": seg_n, "img": uri(seg)},
            {"t": "Bordes", "d": bordes_n, "img": uri(vis)},
        ],
        "descriptores": [
            ["Media de brillo", round(media, 2)], ["Desviación estándar", round(desv, 2)],
            ["Entropía", round(entropia, 2)], ["Área iluminada (%)", round(pct_luz, 2)],
            ["Regiones detectadas", int(regiones)], ["Densidad de bordes (%)", round(dens, 2)],
            ["Contornos", len(cont)],
        ],
    }


# ---------- Escena de ejemplo (para probar sin foto propia) ----------
def escena_ejemplo():
    h, w = 540, 960
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.zeros((h, w, 3), np.float32) + np.array([30, 18, 14], np.float32)
    img[int(h * 0.55):] = [34, 30, 28]
    for x, y, r in [(120, 200, 46), (300, 265, 34), (450, 310, 24), (560, 335, 17), (640, 350, 12)]:
        d2 = (X - x) ** 2 + (Y - y) ** 2
        img += np.exp(-d2 / (2 * (r * 2.4) ** 2))[..., None] * np.array([45, 85, 120], np.float32)
        suelo = np.exp(-((X - x - 60) ** 2 / (2 * (r * 2) ** 2) + (Y - (y + 190 - r)) ** 2 / (2 * (r * .8) ** 2)))
        img += suelo[..., None] * np.array([40, 90, 120], np.float32)
        img[d2 < (r * 0.5) ** 2] = 255
    img += np.random.default_rng(1).normal(0, 3, img.shape)
    return np.clip(img, 0, 255).astype(np.uint8)
