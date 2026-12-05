# ============================================================
# SCRIPT 3: Detección de luminarias por umbralización + contornos
# PROCESA TU PROPIA IMAGEN NOCTURNA
# Genera: fig_pipeline_deteccion.png
# ============================================================
import numpy as np
import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
RUTA_IMAGEN    = 'mi_calle_noche.jpg'  # <-- CAMBIA por tu imagen nocturna
UMBRAL_LUZ     = 150                   # <-- Píxeles más brillantes que esto
AREA_MINIMA    = 100                   # <-- Filtra ruido pequeño
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

img_color = cv2.imread(RUTA_IMAGEN)
if img_color is None:
    raise FileNotFoundError(f"No se encontró '{RUTA_IMAGEN}'.")

gris = cv2.cvtColor(img_color, cv2.COLOR_BGR2GRAY)

# 1) Umbralización (se quedan solo los píxeles brillantes)
_, binaria = cv2.threshold(gris, UMBRAL_LUZ, 255, cv2.THRESH_BINARY)

# 2) Encontrar contornos
contornos, _ = cv2.findContours(
    binaria, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
)

# 3) Dibujar detecciones
detectadas = 0
img_dibujo = img_color.copy()
for c in contornos:
    if cv2.contourArea(c) > AREA_MINIMA:
        x, y, w_, h_ = cv2.boundingRect(c)
        cv2.rectangle(img_dibujo, (x, y), (x + w_, y + h_), (0, 255, 0), 2)
        detectadas += 1

print(f"Imagen               : {RUTA_IMAGEN}")
print(f"Umbral de luz        : {UMBRAL_LUZ}")
print(f"Área mínima          : {AREA_MINIMA}")
print(f"Luminarias detectadas: {detectadas}")

# 4) Figura comparativa
fig, axs = plt.subplots(1, 3, figsize=(15, 4))

axs[0].imshow(cv2.cvtColor(img_color, cv2.COLOR_BGR2RGB))
axs[0].set_title('Imagen original')
axs[0].axis('off')

axs[1].imshow(binaria, cmap='gray')
axs[1].set_title(f'Umbralización τ = {UMBRAL_LUZ}')
axs[1].axis('off')

axs[2].imshow(cv2.cvtColor(img_dibujo, cv2.COLOR_BGR2RGB))
axs[2].set_title(f'Luminarias detectadas: {detectadas}')
axs[2].axis('off')

plt.tight_layout()
plt.savefig('fig_pipeline_deteccion.png', dpi=150)
plt.close()
print("Figura guardada: fig_pipeline_deteccion.png")