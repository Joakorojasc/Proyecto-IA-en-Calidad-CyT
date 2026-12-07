# Quality AI: cómo usarlo

Quality AI mira cada botella con dos cámaras, una a cada lado de la línea, y revisa que tenga sus **dos etiquetas**: la frontal y la trasera. Las botellas pueden pasar giradas: basta con que, juntando lo que ven las dos cámaras, aparezcan las dos etiquetas.

Es un prototipo. **Avisa, pero no saca botellas de la línea**: las saca el operario. Tampoco revisa si la etiqueta es la correcta (SKU) ni su color, solo si está.

## Qué necesitas

- Un computador con **Chrome** y **Python 3.10 o superior**.
- Dos cámaras USB fijas, **cada una en un puerto USB distinto**.
- El modelo entrenado en `frontend/modelos/etiquetas.onnx`.

La primera vez, en la carpeta del proyecto: `pip install -r requirements.txt`.

## Abrir la app

```bash
python scripts/servidor.py
```

y abre **http://localhost:8000/frontend/producto.html** en Chrome. Hay que dejar abierta la ventana negra del servidor mientras se usa.

- Si otro programa usa el puerto 8000 (la página muestra algo como `{"detail":"Not Found"}`), usa otro: `python scripts/servidor.py 8010` y abre `http://127.0.0.1:8010/frontend/producto.html`.
- Si después de actualizar ves la versión antigua, recarga con **Ctrl + Shift + R**.
- El servidor solo acepta conexiones desde el mismo computador. Para abrirlo desde otro equipo de la red: `python scripts/servidor.py --red`.

## 1. Elige las cámaras

En **Monitoreo en vivo** hay dos cuadros, **Cámara A** y **Cámara B**. Arriba de cada imagen hay un menú:

- **Cámara real**: elige la cámara por su nombre. El programa la recuerda para la próxima vez. Si las dos cámaras son del mismo modelo, aparecen como "n.º 1 (ab12)" y "n.º 2 (cd34)": tapa una con la mano para saber cuál es cuál.
- **Simulada**: una línea de mentira, para mostrar el sistema sin cámaras. Con las dos en Simulada, aprieta **Comenzar simulación**.
- **Video de prueba…**: un video grabado que hace de cámara. Se arma con fotos usando `python scripts/yolox/fotos_a_video.py`.
- **No hay (1 cámara con espejo)** (solo en la B): una sola cámara que ve las dos etiquetas gracias a un espejo detrás de la botella.

## 2. Apunta las cámaras

En **Cámaras y modelo**:

1. Elige la cámara arriba de la imagen.
2. Ajusta el **recuadro** para que la botella quede al centro, de la tapa a la base de la etiqueta.
3. Pon una botella y gírala una vuelta completa mirando **Ahora ve**: en todo momento debería reconocer al menos una etiqueta. La caja dorada es la frontal y la azul, la trasera.
4. Repite con la otra cámara.

Ahí mismo está la **exigencia para aprobar** (85% por defecto): qué tan seguro tiene que estar el sistema, juntando las dos cámaras, de que cada etiqueta está.

## 3. Revisa

1. En **Monitoreo en vivo**, deja **Disparo automático** encendido.
2. Deja los recuadros vacíos unos segundos, hasta que diga **Esperando botella**.
3. Las botellas se registran solas al cruzar la franja dorada. También se puede registrar a mano con la barra espaciadora.

Cada botella queda como:

- **OK · las 2**: entre las dos cámaras se vieron la frontal y la trasera.
- **Rechazo**: falta una etiqueta (se indica cuál) o el sistema no estuvo seguro (queda marcada como *dudosa*).
- **No revisada**: una cámara no vio la botella. **Cuenta como rechazo**, nunca como OK.

Con el disparo automático **apagado**, la app queda en modo prueba: muestra en vivo lo que ve cada cámara, sin alertas.

## 4. La alerta

Cuando una botella sale mal, la pantalla se pone **roja** y suena hasta que aprietas **Reconocer** (o Enter). Si hay varios rechazos seguidos aparece **Revisar etiquetadora**: puede que se haya acabado un rollo o que la etiquetadora esté atascada.

Si una cámara queda **tapada, a oscuras, encandilada, congelada, desenfocada, movida o desconectada** por más de 2 segundos, aparece **CÁMARA A SIN VISIÓN** (o B). Mientras dure, las botellas quedan como **No revisadas**. Si moviste la cámara a propósito, aprieta **Reaprender fondo** bajo su imagen.

## 5. Prueba de validación con operario

Sirve para medir el sistema en la línea antes de confiar en él. Se activa en **Ajustes → Prueba de validación con operario**.

- El operario trabaja como siempre. El sistema decide en paralelo y, en vez de la pantalla roja, da **un pitido corto** por cada botella que rechaza.
- En **Monitoreo**, aprieta **R** (o el botón dorado) cada vez que el operario saca una botella.
- El panel compara las dos decisiones: **coinciden**, **solo el sistema** (posible falsa alarma) y **solo el operario** (el sistema la dejó pasar: lo más importante de revisar).
- **Descargar comparación (CSV)** deja todo en Excel.

Para que el pitido no influya en el operario, conviene que lo escuche solo quien aprieta R (con audífonos) o apagar el sonido.

## 6. Resultados

En **Registro** hay una fila por botella: qué vio cada cámara, el resultado y el motivo. **Descargar CSV (Excel)** baja la lista.

Con el servidor, todo queda además en la carpeta **`datos/`** del proyecto:

- `datos/registro.sqlite`: todas las botellas y los eventos de las cámaras.
- `datos/fotos/AAAA-MM-DD/`: la foto de cada botella rechazada, no revisada o dudosa, de las dos cámaras. Con el número de la botella (por ejemplo B00012) se encuentra su foto.

El indicador **Respaldo en disco** de arriba dice si se está guardando. Para bajar otras fechas: `http://localhost:8000/api/registro.csv?desde=2026-11-01&hasta=2026-11-06`.

## Para que funcione bien

- **Deja la ventana de Quality AI visible.** Si la minimizas o cambias de pestaña, las botellas de ese rato no se revisan.
- **Exposición corta y buena luz**, pareja y sin reflejos directos sobre la etiqueta. En Ajustes se le puede pedir exposición corta a la cámara; si no lo permite, sube la luz.
- **Deja espacio entre las botellas**, para que el disparo las distinga.
- **Mantén las cámaras fijas.** Si se mueven, vuelve a revisar el recuadro en Cámaras y modelo.

## Si algo no funciona

| Qué pasa | Qué hacer |
|---|---|
| La cámara no se activa | Revisa que esté conectada, permite la cámara en Chrome y cierra otros programas que la usen (Zoom, Teams). |
| Dice "Falta el modelo" | Copia `etiquetas.onnx` a `frontend/modelos/` y aprieta **Volver a cargar el modelo** en Cámaras y modelo. |
| Dice que corre en el navegador | Falta `onnxruntime` u `opencv-python`: `pip install -r requirements.txt` y reinicia el servidor. |
| No cuenta las botellas | Deja el recuadro vacío y aprieta **Reaprender fondo**. Si sigue igual, sube **Sensibilidad del disparo** en Cámaras y modelo. |
| Cuenta botellas que no existen | Baja la **Sensibilidad del disparo**. |
| Muchas **No revisadas** | Una cámara no ve todas las botellas. Revisa el recuadro de cada una y, si no están una frente a la otra, el **desfase** en Ajustes. |
| Rechaza botellas buenas | Revisa la luz y **Ahora ve**. Si falla siempre en la misma posición, el modelo necesita más fotos de ese caso (ver `YOLOX_PASO_A_PASO.md`). |
| Dice **Sin respaldo en disco** | Abre la página con `python scripts/servidor.py`. |
