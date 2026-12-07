"""Arma un video con las fotos de la botella, para usarlo como "cámara" en la app sin tener cámaras ni botellas.

En la app: Monitoreo → menú de la Cámara A (o B) → "Video de prueba…" → elegir el video. YOLOX revisa el video
en vivo igual que una cámara (con el disparo apagado se ven las cajas y "Ahora ve").

Uso:
    python scripts/yolox/fotos_a_video.py                                  # todas las fotos de datos_yolox/fotos
    python scripts/yolox/fotos_a_video.py --prefijo cam_1117_1625 --salida datos_yolox/video_a.webm
    python scripts/yolox/fotos_a_video.py --fps 3 --max 200
    python scripts/yolox/fotos_a_video.py --prefijo cam_1117_162 --tramo 0-12 --tramo 30-41 --salida datos_yolox/video_a_corto.webm

--tramo deja solo esos segundos del video completo (el que se arma con los mismos --prefijo y --fps): mira el
video completo, anota los segundos que quieres mostrar y vuelve a armarlo con uno o más --tramo.

Las fotos van en orden de nombre (el orden en que se sacaron), así el video muestra la botella girando.
El video es WebM (VP8): Chrome lo reproduce. Requiere: pip install opencv-python
"""
import argparse
import os
import sys

import cv2

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--carpeta", default=os.path.join(RAIZ, "datos_yolox", "fotos"))
    p.add_argument("--prefijo", default="", help="solo las fotos cuyo nombre empieza así (una sesión)")
    p.add_argument("--salida", default=os.path.join(RAIZ, "datos_yolox", "video_demo.webm"))
    p.add_argument("--fps", type=float, default=4, help="fotos por segundo en el video (por defecto 4)")
    p.add_argument("--max", type=int, default=400, help="máximo de fotos, repartidas en toda la carpeta")
    p.add_argument("--ancho", type=int, default=1280)
    p.add_argument("--tramo", action="append", default=[], help="segundos a dejar, como 10-25 (se puede repetir)")
    a = p.parse_args()

    fotos = sorted(f for f in os.listdir(a.carpeta)
                   if f.lower().endswith((".jpg", ".jpeg", ".png")) and f.startswith(a.prefijo) and "_cajas" not in f)
    if not fotos:
        sys.exit(f"No encontré fotos en {a.carpeta}" + (f" que empiecen con {a.prefijo}" if a.prefijo else ""))
    paso = max(1, len(fotos) // a.max)
    fotos = fotos[::paso][:a.max]
    if a.tramo:
        elegidas = []
        for t in a.tramo:
            try:
                ini, fin = (float(x) for x in t.split("-"))
            except ValueError:
                sys.exit(f"Tramo mal escrito: {t}. Usa segundos, como 10-25.")
            elegidas += fotos[int(ini * a.fps):int(fin * a.fps)]
        fotos = elegidas
        if not fotos:
            sys.exit("Los tramos no tienen fotos: revisa que estén dentro de la duración del video completo.")

    primera = cv2.imread(os.path.join(a.carpeta, fotos[0]))
    alto = round(primera.shape[0] * a.ancho / primera.shape[1]) // 2 * 2
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    video = cv2.VideoWriter(a.salida, cv2.VideoWriter_fourcc(*"VP80"), a.fps, (a.ancho, alto))
    if not video.isOpened():
        sys.exit("OpenCV no pudo crear el video WebM. Actualiza: pip install -U opencv-python")
    for f in fotos:
        img = cv2.imread(os.path.join(a.carpeta, f))
        if img is not None:
            video.write(cv2.resize(img, (a.ancho, alto), interpolation=cv2.INTER_AREA))
    video.release()
    print(f"Listo: {a.salida} · {len(fotos)} fotos · {len(fotos) / a.fps:.0f} s")
