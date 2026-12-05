# ============================================================
# SCRIPT 1: Luminancia, histograma y umbralización
# PROCESA TU PROPIA IMAGEN
# Genera: fig_histograma_luminancia.png
# ============================================================
import numpy as np
import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
RUTA_IMAGEN = 'mi_calle.jpg'   # <-- CAMBIA por el nombre de tu imagen
UMBRAL = 60                    # <-- Ajusta según tu imagen (ver histograma)
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

# 1) Cargar imagen (a color) y convertir a gris
img_color = cv2.imread(RUTA_IMAGEN)
if img_color is None:
    raise FileNotFoundError(f"No se encontró '{RUTA_IMAGEN}'. Verifica el nombre.")

# (Opcional) Redimensionar si es muy grande
# img_color = cv2.resize(img_color, (800, int(800*img_color.shape[0]/img_color.shape[1])))

gris = cv2.cvtColor(img_color, cv2.COLOR_BGR2GRAY)

# 2) Métricas
lum = float(np.mean(gris))
hist, _ = np.histogram(gris, bins=8, range=(0, 256))
oscuros = float(np.sum(gris < 64) / gris.size * 100)
clas = "MAL ILUMINADA" if lum < UMBRAL else "BIEN ILUMINADA"

print(f"Imagen               : {RUTA_IMAGEN}")
print(f"Tamaño               : {gris.shape}")
print(f"Luminancia promedio  : {lum:.2f}")
print(f"% píxeles oscuros    : {oscuros:.2f}%")
print(f"Histograma (8 bins)  : {hist.tolist()}")
print(f"Umbral usado         : {UMBRAL}")
print(f"Clasificación        : {clas}")

# 3) Figura: imagen original + histograma
fig, axs = plt.subplots(1, 2, figsize=(12, 4))

axs[0].imshow(cv2.cvtColor(img_color, cv2.COLOR_BGR2RGB))
axs[0].set_title('Imagen original')
axs[0].axis('off')

axs[1].hist(gris.ravel(), bins=32, range=(0, 256),
            color='steelblue', edgecolor='black')
axs[1].axvline(UMBRAL, color='red', linestyle='--',
               label=f'Umbral τ = {UMBRAL}')
axs[1].axvline(lum, color='green', linestyle='-.',
               label=f'Media = {lum:.1f}')
axs[1].set_title('Histograma de luminancia')
axs[1].set_xlabel('Nivel de gris')
axs[1].set_ylabel('Frecuencia')
axs[1].legend()

plt.tight_layout()
plt.savefig('fig_histograma_luminancia.png', dpi=150)
plt.close()
print("\nFigura guardada: fig_histograma_luminancia.png")