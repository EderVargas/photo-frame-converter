# Marco digital: fotos y videos

El marco lee las fotos del celular y los videos simples. Se pierde con las fotos que pasaron por WhatsApp, con el H.265, con un video enorme, y con el giro que el celular guarda como etiqueta en vez de dejarlo en la imagen. Este proyecto limpia las fotos. El de al lado prepara los videos. El comando de abajo usa los dos.

Hacen falta los dos proyectos, como carpetas hermanas. Si uno se mueve de lugar, el comando deja de encontrar al otro.

| Proyecto | Carpeta | De qué se encarga |
| --- | --- | --- |
| Este | `C:\SFP\proyectosPersonales\photo-frame-converter` | Fotos, y el comando que corre todo |
| Videos | `C:\SFP\proyectosPersonales\voltearVideos` | Videos, con la GeForce y ffmpeg |

## Cada vez que haya que cargar el marco

Los archivos van sueltos en una sola carpeta. Fotos y videos pueden ir mezclados. Las subcarpetas no se recorren: si quedaron adentro de otra carpeta, el comando no las ve.

1. Junta en una carpeta los JPG, PNG, WEBP y videos que quieras poner en el marco.
2. Abre una terminal en este proyecto y corre:

```bat
cd C:\SFP\proyectosPersonales\photo-frame-converter
.venv\Scripts\python preparar.py "E:\carpeta-con-todo" "E:\para-el-marco"
```

3. Si no hay errores, el final dice `Listo para copiar al marco` y la ruta de salida.
4. Copia el contenido de esa carpeta a la USB. La USB va en FAT32, que es lo que el marco lee.
5. Los originales no se tocan. Se puede borrar la carpeta de salida y volver a correr.

En la salida quedan los JPG y los MP4 juntos. Esa carpeta es la que va al marco.

Sin argumentos, lee `imagenes` y escribe en `convertidas`, las dos al lado de `preparar.py`:

```bat
.venv\Scripts\python preparar.py
```

## Una sola vez en esta computadora

En este proyecto hace falta Pillow. En el de videos hace falta ffmpeg, que entra con el entorno. `python` no está en el PATH: el lanzador es `py -3`.

```bat
cd C:\SFP\proyectosPersonales\photo-frame-converter
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

```bat
cd C:\SFP\proyectosPersonales\voltearVideos
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

La primera corrida de videos puede tardar un poco más: `static-ffmpeg` descarga el binario y lo deja dentro de `.venv`. No hace falta instalar ffmpeg en Windows.

La GeForce de este equipo es una GTX 960M. El encoder de video está en `nvidia`. Si un video falla al codificar, el controlador y el cambio a `cpu` están en `voltearVideos\AGENTS.md`, sección GPU.

## Qué le pasa a cada archivo

| Archivo | Qué hace el barrido |
| --- | --- |
| JPG, JPEG, PNG, WEBP | JPEG baseline, sin perfil de color, lado máximo 1280x720 |
| Video H.264 que el marco ya reprodujo | Se copia tal cual |
| Video con giro de celular, H.265, más de 1920 en el lado largo, nivel mayor a 4.0, o más de 20 Mbps | Se vuelve a codificar |

El video recodificado queda en H.264, con el giro escrito en los pixeles y la etiqueta de rotación en 0. Si se veía vertical en el teléfono, sale vertical. El lado largo queda en 1920 como máximo, sin agrandar los que ya son más chicos. El tope de bitrate de esa copia nueva es 16 Mbps, al lado de un 1080p de unos 15 Mbps que el marco sí reprodujo. El audio se copia; si el contenedor no lo acepta, el segundo intento lo guarda en AAC a 160 kbps.

Esos límites salieron de una prueba en el marco, con los videos de `E:\Loaded20261116\Videos` agrupados por tipo:

| Grupo | En el marco | Consecuencia |
| --- | --- | --- |
| H.264 chico, horizontal, sin giro | Entró bien | Se copia |
| H.264 con etiqueta de giro | Entró de lado | Hay que hornear el giro |
| Vertical ya en los pixeles, sin giro | Entró bien, vertical | Un vertical no se tumba |
| 1920x1080, High, nivel 4.0, unos 15 Mbps | Entró bien | 1080p y el perfil High sirven |
| H.265 | No entró | Hay que pasarlo a H.264 |
| Nivel 5.0, unos 38 Mbps, o resolución por encima de 1920 | No entró | Hay que bajar nivel, peso o tamaño |

Un H.265 se decodifica en el procesador: la 960M no decodifica H.265 por hardware. La codificación a H.264 sí va por la GeForce. Esos videos tardan más que un H.264.

## Qué no hace este barrido

El proyecto de videos tiene otras dos salidas. No entran en `preparar.py` porque piden otra cosa.

| Comando, desde `voltearVideos` | Para qué |
| --- | --- |
| `.venv\Scripts\python voltear.py` | Tumba un vertical a horizontal, el video entero. Lee `input\` y escribe `output\` |
| `.venv\Scripts\python comprimir.py` | Baja el peso para WhatsApp, tope 180 MB. Lee `output\` y escribe `whatsapp\` |
| `.venv\Scripts\python marco.py` | Solo la mitad de video del barrido. Lee `input\` y escribe `marco\`, o las dos carpetas que se le pasen |

`marco.py` también acepta carpetas, por si las fotos ya están listas y solo hay videos:

```bat
cd C:\SFP\proyectosPersonales\voltearVideos
.venv\Scripts\python marco.py "E:\solo-videos" "E:\para-el-marco"
```

El detalle de cada script, la GPU y las variables editables están en `voltearVideos\AGENTS.md`.

## Si algo sale mal

`[ERROR] La carpeta de entrada no existe`
La ruta del primer argumento no está. Las comillas hacen falta cuando la ruta tiene espacios.

`No hay fotos ni videos sueltos en esa carpeta`
En esa carpeta solo hay subcarpetas u otros archivos. Hay que subir los archivos un nivel, o apuntar el comando a la carpeta que sí los tiene sueltos.

`No está el proyecto de videos` o `Falta el entorno de voltearVideos`
El proyecto de videos no está al lado de este, o falta el `.venv`. La sección de más arriba deja el entorno creado.

Una foto dice `[ERROR]`
Esa imagen no se pudo leer. El resto sigue. El video también sigue.

Un video dice `[error]` y al final `Fallos`
Ese video no quedó en la salida. Si el mensaje habla de NVENC o del controlador, la sección GPU de `voltearVideos\AGENTS.md` dice cómo pasar el encoder a `cpu` en `marco.py`. La variable es `ENCODER`, al inicio del archivo.

La salida pesa más de 4 GB en un solo archivo
La USB en FAT32 no copia un archivo de más de 4 GB. A 16 Mbps eso aparece en un video de alrededor de media hora o más. Este barrido no parte videos.

## Solo las fotos

`convertir.py` hace únicamente las imágenes. Sirve si en la carpeta no hay videos.

```bat
.venv\Scripts\python convertir.py "E:\carpeta-con-fotos" "E:\para-el-marco"
```

Sin argumentos lee `imagenes` y escribe en `convertidas`. Acepta `.jpg`, `.jpeg`, `.png` y `.webp`. Cada una sale como `.jpg` con el mismo nombre.

Con cada imagen:

- La pasa a RGB, sin perfil de color ni metadatos
- La achica solo si pasa de 1280x720, manteniendo la proporción
- La guarda como JPEG baseline (`progressive=False`)

El JPEG progresivo es el que WhatsApp suele dejar y el que este marco no lee. El baseline es el JPEG de siempre. El tope de 1280x720 es el de las fotos. Los videos usan otro tope, 1920 en el lado largo, porque un 1080p sí se reprodujo.

## Tecnologías

- Python 3
- Pillow, en este proyecto
- ffmpeg y la GeForce, en `voltearVideos`
