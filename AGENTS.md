# photo-frame-converter

El marco digital y el barrido de una carpeta con fotos y videos. El procedimiento para hacerlo, pensado para cuando pasa tiempo entre una carga y la siguiente, esta en `README.md`. Este archivo es el mapa para no desarmar eso.

## Los dos proyectos

Siguen separados, como carpetas hermanas:

- `C:\SFP\proyectosPersonales\photo-frame-converter` — fotos, y el comando que corre todo (`preparar.py`)
- `C:\SFP\proyectosPersonales\voltearVideos` — videos (`marco.py`, mas `voltear.py` y `comprimir.py`)

`preparar.py` convierte las fotos de esta carpeta y llama a `voltearVideos\marco.py` con el Python de ese `.venv`. Si un proyecto se mueve, el otro deja de encontrarlo.

## Comandos

Cada vez, con fotos y videos sueltos en una carpeta (las subcarpetas no entran):

```
.venv\Scripts\python preparar.py "E:\carpeta-con-todo" "E:\para-el-marco"
```

Solo fotos: `convertir.py`, con los mismos dos argumentos. Videos a horizontal a proposito, o bajo el tope de WhatsApp: estan en el otro proyecto y no forman parte de este barrido. El detalle esta en `README.md` y en `voltearVideos\AGENTS.md`.

## Al cambiar este proyecto

Las fotos se quedan en JPEG baseline, sin perfil de color, tope 1280x720. Ese tope es el de las fotos. El de los videos (1920, H.264, giro horneado) vive en `marco.py` y salio de una prueba en el marco. No se copia el tope de las fotos a los videos, ni se mete ffmpeg en este repositorio.

Los originales no se modifican. La salida es una carpeta con JPG y MP4 juntos, lista para una USB en FAT32.
