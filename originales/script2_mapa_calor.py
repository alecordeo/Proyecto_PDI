import numpy as np
import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RUTA_IMAGEN = 'mi_calle.jpg'
BLOQUE = 25
UMBRAL = 60

img_color = cv2.imread(RUTA_IMAGEN)
if img_color is None:
    raise FileNotFoundError(f"No se encontró '{RUTA_IMAGEN}'.")

gris = cv2.cvtColor(img_color, cv2.COLOR_BGR2GRAY)

h, w = gris.shape
filas = max(1, h // BLOQUE)
cols = max(1, w // BLOQUE)
alto_ef = filas * BLOQUE
ancho_ef = cols * BLOQUE
gris_rec = cv2.resize(gris, (ancho_ef, alto_ef))

mapa_lum = np.zeros((filas, cols))
for i in range(filas):
    for j in range(cols):
        region = gris_rec[i*BLOQUE:(i+1)*BLOQUE, j*BLOQUE:(j+1)*BLOQUE]
        mapa_lum[i, j] = np.mean(region)

total = filas * cols
oscuros = int(np.sum(mapa_lum < UMBRAL))
print(f"Imagen               : {RUTA_IMAGEN}")
print(f"Bloques analizados   : {total} ({filas}x{cols})")
print(f"Bloques con déficit  : {oscuros} ({oscuros/total*100:.1f}%)")
print(f"Luminancia media     : {np.mean(mapa_lum):.2f}")

plt.figure(figsize=(10, 6))
plt.imshow(mapa_lum, cmap='jet', interpolation='nearest', vmin=0, vmax=255)
plt.colorbar(label='Luminancia promedio')
plt.title(f'Mapa de calor de iluminación — {RUTA_IMAGEN}')
plt.xlabel('Bloque horizontal')
plt.ylabel('Bloque vertical')
plt.tight_layout()
plt.savefig('fig_mapa_calor_iluminacion.png', dpi=150)
plt.close()
print("Figura guardada: fig_mapa_calor_iluminacion.png")