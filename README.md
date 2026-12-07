# Quality AI

Sistema de visión para la línea de envasado de Viña Concha y Toro. Dos cámaras, una a cada lado de la línea, miran cada botella y un modelo entrenado (YOLOX) revisa que tenga su **etiqueta frontal** y su **etiqueta trasera**, aunque pase girada. Si falta una, avisa al operario con una alerta en pantalla y sonido, y guarda la foto como evidencia.

## Empezar

```bash
pip install -r requirements.txt
python scripts/servidor.py
```

Abre **http://localhost:8000/frontend/producto.html** en Chrome. El modelo va en `frontend/modelos/etiquetas.onnx`.

## Documentos

| Documento | Para qué |
|---|---|
| `docs/Documentacion_Quality_AI.pdf` | Documentación del software: cómo funciona, instalación, funcionalidades, estructura y dónde modificar. |
| `docs/INSTRUCCIONES_DE_USO.md` | Manual de la app, paso a paso. |
| `docs/YOLOX_PASO_A_PASO.md` | Cómo juntar fotos, marcarlas, entrenar el modelo y cargarlo en la app. |

## Qué hay en el repositorio

```
frontend/producto.html      la app (se abre en Chrome; no hay que compilar nada)
frontend/*.js               disparo, decisión con 2 cámaras, detector, vigilante de cámaras, simulación, respaldo
frontend/modelos/           el modelo entrenado (etiquetas.onnx)
scripts/servidor.py         servidor local: abre la app, corre el modelo en Python y guarda el registro en datos/
scripts/yolox/              herramientas del modelo: capturar fotos, preparar el dataset, entrenar, probar, armar videos
scripts/test_*              pruebas automáticas
docs/                       manuales, informe de avance y presentaciones
datos/                      (se crea solo) registro de botellas y fotos de los rechazos
```

## Pruebas

```bash
node scripts/test_botella.js && node scripts/test_disparo.js && node scripts/test_salud.js && node scripts/test_yolox.js && node scripts/test_detector.js && node scripts/test_capacidad.js
python scripts/test_servidor.py
```
