# Generador Blum Blum Shub

Proyecto de Modelos Matemáticos y Simulación, 5.º Software B, Universidad Técnica Estatal de Quevedo.

Genera números pseudoaleatorios con el algoritmo Blum Blum Shub y los valida con las pruebas de medias, varianza, Kolmogorov-Smirnov y corridas arriba y abajo.

![Ventana de la aplicación](generador-bbs/imagenes/aplicacion.png)

## Contenido

| Material | Descripción |
|---|---|
| [Aplicación](generador-bbs) | Programa en Python con Tkinter, instrucciones de uso y pruebas |
| [Informe técnico](Exposicion_BBS/informe_bbs.pdf) | PDF; el código LaTeX está en [Exposicion_BBS](Exposicion_BBS) |
| [Diapositivas](https://canva.link/7po235sgab6orss) | Presentación en Canva |
| [Guion](Exposicion_BBS/guion_bbs.pdf) | Texto de cada integrante y pasos de la demostración |

## Abrir la aplicación

1. Pulse **Code**, luego **Download ZIP**, y descomprima el archivo.
2. Entre a la carpeta `generador-bbs`.
3. En Windows, haga doble clic en `Abrir_BBS.bat`. En Linux o macOS, ejecute `python3 bbs_app.py`.

Necesita Python 3.8 o superior. Los pasos de uso están en el [README de la aplicación](generador-bbs/README.md).

## Compilar el informe

Con una distribución de LaTeX instalada, ejecute dentro de `Exposicion_BBS`:

```
latexmk -pdf informe_bbs.tex
```

El Anexo B del informe imprime la copia de `bbs_app.py` que está en esa carpeta. Si cambia la aplicación, actualice también esa copia.

## Integrantes

- Fuertes Arraes Edson Daniel
- Gutiérrez Ortega Génesis Adriana
- Mendoza Párraga Andy Jhoel
- Morales Sánchez Gary Alejandro
- Nieves Sánchez Jimmy Samuel

Docente: Ing. Moreira Zamora Luis Enrique, MSc.
