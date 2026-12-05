# Quality AI: cómo usarlo

Quality AI mira cada botella con una o dos cámaras, una a cada lado de la línea, y revisa que tenga sus **dos etiquetas**: la frontal y la trasera. Las botellas pueden pasar giradas: no importa en qué cámara aparezca cada etiqueta. Basta con que, juntando lo que ven las dos cámaras, aparezcan las dos.

> **Importante:** es un prototipo en etapa de prueba. Por ahora solo avisa: **no saca botellas de la línea**. Tampoco revisa si la etiqueta es la correcta (SKU) ni el color, solo si está.

## Qué necesitas

- Un computador con **Chrome**.
- Una o dos cámaras USB fijas, **cada una en un puerto USB distinto**.
- Una botella con sus dos etiquetas y una botella **sin etiquetas**, para enseñarle al programa.

Para abrirlo, en la carpeta del proyecto ejecuta `python3 scripts/servidor.py` y abre `http://localhost:8000/frontend/producto.html` en Chrome. Si otro programa ya usa el puerto 8000 (la página muestra algo como `{"detail":"Not Found"}`), usa otro: `python3 scripts/servidor.py 8010` y abre `http://127.0.0.1:8010/frontend/producto.html`. Si después de una actualización ves la versión antigua, recarga con **Cmd + Shift + R** (Mac) o **Ctrl + Shift + R** (Windows).

El servidor solo acepta conexiones desde el mismo computador. Si de verdad hace falta abrirlo desde otro equipo de la red, usa `python3 scripts/servidor.py --red` (cualquiera en esa red podrá entrar).

## 1. Elige la fuente de cada cámara

En **Monitoreo en vivo** hay dos cuadros: **Cámara A** y **Cámara B**. Arriba de cada imagen hay un menú:

- **Cámara real**: elige la cámara por su nombre. El programa la recuerda para la próxima vez.
- **Simulada**: una cámara de mentira que ve la botella girada al azar. Sirve mientras haya una sola cámara. Si eliges **Simulada** en las dos, la línea simulada parte cuando aprietas **Comenzar simulación** (y se detiene con **Detener simulación**).
- **Video de prueba…**: un video grabado, para probar sin estar en la línea.
- **No hay (1 cámara con espejo)** (solo en la B): una sola cámara que ve las dos etiquetas gracias a un espejo detrás de la botella.

Conectar la segunda cámara es solo elegirla en el menú de la Cámara B.

## 2. Elige el detector

En **Calibración → Detector de etiquetas**:

- **YOLOX (modelo entrenado)**, recomendado: copia el modelo a `frontend/modelos/etiquetas.onnx` (guía: `docs/YOLOX_PASO_A_PASO.md`). No necesita los 14 pasos: ajusta el recuadro y revisa con **Ahora ve**. Las dos cámaras deciden juntas con la probabilidad de cada etiqueta: OK desde 90%, dudosa entre 50% y 90%, rechazo bajo 50%.
- **Clásico (fotos de calibración)**: sigue el paso 3. Sirve para partir sin modelo, pero falla con la botella girada.

**Dónde corre YOLOX:** si abriste la página con `scripts/servidor.py`, el modelo corre en **Python, en ese mismo servidor** (necesita `pip install onnxruntime opencv-python`): unos 40 ms por foto, y la pantalla no se congela. Calibración dice "corre en Python en el servidor local". Si el servidor no puede, corre en el navegador (más lento). Bajo cada cámara, en modo prueba, aparece "YOLOX: X ms por foto": a 10.000 botellas por hora conviene que sea menos de ~180 ms.

**Umbral de aprobación:** con 90%, una botella buena vista con 89% por una sola cámara queda como dudosa. Mientras el modelo se entrena con fotos de la línea, conviene probar con 85%.

**Dos cámaras enfrentadas:** en **Ajustes → Juntar las 2 cámaras**, pon el **desfase en 0 ms**: las dos ven la botella al mismo tiempo.

**Dos cámaras iguales (dos Pc02):** en el menú aparecen como "n.º 1 (ab12)" y "n.º 2 (cd34)". Tapa una con la mano para saber cuál es cuál.

## 3. Calibra con el detector clásico (la primera vez, y si cambias de producto, mueves la cámara o cambia la luz)

Entra a **Calibración**. Se calibra por **tipo de etiqueta**, no por cámara.

**Misma posición y encuadre, solo cambia la etiqueta:** la cámara, la luz y el recuadro no se mueven entre una foto y otra. La botella va siempre en el mismo lugar, al centro del recuadro. Lo único que cambia es qué etiqueta mira a la cámara y cuánto está girada.

1. Ajusta el recuadro para que la botella quede al centro y ocupe casi todo su ancho.
2. Sigue los 14 pasos de la guía. Cada paso muestra un dibujo visto desde arriba: la etiqueta frontal en dorado, la trasera en azul y la cámara abajo.
   - Frontal de frente, girada 30° y 60° a cada lado.
   - Trasera de frente, girada 30° y 60° a cada lado.
   - De lado, con la frontal a la derecha y después a la izquierda.
   - Botella sin etiquetas, de frente y girada.
3. En cada paso aprieta **Capturar** (o la barra espaciadora). La guía pasa sola al siguiente.
4. Bajo la imagen aparece **Ahora ve:**. Gira la botella y revisa que reconozca bien cada etiqueta.

## 4. Empieza a revisar

1. Vuelve a **Monitoreo en vivo** con **Disparo automático** encendido.
2. Deja los recuadros vacíos unos segundos, hasta que diga **Esperando botella**.
3. Las botellas se registran solas al cruzar la franja dorada.

Cada botella queda como:

- **OK · las 2**: entre las dos cámaras se vieron la frontal y la trasera.
- **Rechazo** (o **Marcada**, en modo sombra): falta una etiqueta. Se indica cuál.
- **No revisada**: una cámara no vio la botella. **Cuenta como rechazo**, nunca como OK.

## 5. La alerta

Cuando falta una etiqueta, la pantalla se pone **roja** y suena un pitido hasta que aprietas **Reconocer** (o Enter). Si se juntan varios rechazos seguidos aparece **Revisar etiquetadora**: puede que se haya acabado un rollo o que la etiquetadora esté atascada.

### Validación con un operario (prueba en la línea)

Para comprobar el sistema en una línea donde un operario revisa las etiquetas a mano: **Ajustes → Alerta para el operador → Modo validación con operario**.

- Por cada botella que el sistema rechaza suena **un pitido corto**, sin la ventana roja: no interrumpe el trabajo.
- En **Monitoreo**, aprieta **R** (o el botón dorado) cada vez que el operario saca una botella.
- El panel compara las dos decisiones: **coinciden**, **solo el sistema** (posible falsa alarma) y **solo el operario** (el sistema la dejó pasar: lo más importante de revisar).
- Un rechazo y un retiro se emparejan si están a menos de 10 s (ajustable). **Descargar comparación (CSV)** deja todo en Excel.

### Cámara sin visión

Si una cámara queda **tapada, a oscuras, encandilada, congelada, desenfocada, movida de su lugar o desconectada** por más de 2 segundos, aparece la alerta roja **CÁMARA A SIN VISIÓN** (o B), su cuadro se marca en rojo y suena el pitido. Mientras dure, las botellas que pasen **no se revisan** y quedan como **No revisadas**: nunca como OK. Cuando la cámara vuelve a ver, se avisa cuánto tiempo estuvo ciega. Todo queda anotado en **Registro → Eventos de las cámaras**.

Si dice que **muchas fotos salen movidas**, es solo un aviso: acorta la exposición o sube la luz.

Para probarlo, tapa la cámara con la mano unos segundos. Con las dos cámaras simuladas, usa **Ajustes → Cámara sin visión → Simular 8 segundos**. Si moviste la cámara a propósito, aprieta **Reaprender fondo** (y recalibra si cambió el encuadre).

## 6. Revisa y guarda los resultados

En **Registro** hay una fila por botella: qué vio cada cámara, el resultado y el motivo. Con **Descargar CSV (Excel)** obtienes la lista en un archivo.

**Respaldo en disco.** Si abriste la página con `python3 scripts/servidor.py`, cada botella se guarda además en la carpeta **`datos/`** del proyecto:

- `datos/registro.sqlite`: todas las botellas y los eventos de las cámaras.
- `datos/fotos/AAAA-MM-DD/`: la foto de cada botella **rechazada, no revisada o dudosa**, de las dos cámaras. Sirve de evidencia: con el número de la botella (B00012) se encuentra su foto. Las botellas OK no guardan foto.

El indicador **Respaldo en disco** de arriba dice si se está guardando. Si el servidor se cae, las botellas quedan pendientes y se mandan cuando vuelva. En **Registro** está el enlace **foto A / foto B** de cada rechazo y los botones **CSV del disco (hoy)** y **CSV de eventos**. Para otras fechas: `http://localhost:8000/api/registro.csv?desde=2026-11-01&hasta=2026-11-06`. Si queda menos de 500 MB libres, se dejan de guardar fotos (las filas sí).

## Ajustes de cámara

- **Exposición corta** (1/1000 s o menos), para que la botella en movimiento no salga movida. En **Ajustes** puedes pedírsela a la cámara; si la cámara no lo permite, usa más luz.
- **Buena luz**, pareja y fija, sin reflejos directos sobre la etiqueta.
- **720p** a 30 cuadros por segundo.
- **Cada cámara en un puerto USB distinto**, idealmente de otro controlador. Dos cámaras en el mismo hub pierden cuadros.
- En el registro, la columna **foto movida** avisa cuando una foto salió borrosa. Si aparece seguido, acorta la exposición o sube la luz.

## Para que funcione bien

- **Deja la ventana de Quality AI visible.** Si la minimizas o cambias de pestaña, las botellas de ese rato **no se revisan**.
- **Deja espacio entre las botellas**: el hueco tiene que ser mayor que la franja dorada más lo que avanza la botella en 2 cuadros.
- **Mantén la cámara y la luz estables.** Evita que pasen manos por el recuadro.

## Si algo no funciona

| Qué pasa | Qué hacer |
|---|---|
| La cámara no se activa | Revisa que esté conectada, permite la cámara en Chrome y cierra otros programas que la usen, como Zoom o Teams. |
| Se ve otra cámara | Elige la correcta en el menú de esa cámara. |
| Dice "Falta calibrar" | Haz el paso 3 (detector clásico). |
| Dice "Falta el modelo YOLOX" | Copia `etiquetas.onnx` a `frontend/modelos/` o cárgalo en Calibración. Si dice que no pudo cargar ONNX Runtime, corre `python scripts/yolox/bajar_ort.py` con internet. |
| Dice que el recuadro lleva mucho rato ocupado | Saca lo que esté frente a la cámara. Si no hay nada, aprieta **Reaprender fondo**. |
| No cuenta las botellas | Deja el recuadro vacío y aprieta **Reaprender fondo**. Si sigue igual, sube **Sensibilidad del disparo** en Calibración. |
| Muchas botellas **No revisadas** | Una cámara no está viendo todas las botellas, o el **desfase** entre cámaras no corresponde (Ajustes → Juntar las 2 cámaras). |
| Alerta **SIN VISIÓN** | Lee la causa en la alerta: destapa o limpia el lente, revisa la luz, el foco y el cable USB. Si moviste la cámara a propósito, **Reaprender fondo**. |
| Dice **Sin respaldo en disco** | Abre la página con `python3 scripts/servidor.py` (no con `python -m http.server`). |
| Rechaza botellas buenas | Mejora la luz, revisa **Ahora ve** en Calibración y agrega fotos en los pasos donde falla. |

**Si ves una botella marcada de forma incorrecta,** avísale al equipo del proyecto con el número de la botella que aparece en el Registro.
