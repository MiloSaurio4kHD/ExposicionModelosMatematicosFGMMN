# Generador Blum Blum Shub

Aplicación de escritorio que genera números pseudoaleatorios con el algoritmo Blum Blum Shub (BBS) y comprueba, con un 95 % de confianza, si superan cuatro pruebas: medias, varianza, Kolmogorov-Smirnov y corridas arriba y abajo.

![Ventana de la aplicación](imagenes/aplicacion.png)

## Cómo abrirla

- **Windows:** doble clic en `Abrir_BBS.bat`. Si aparece un aviso de seguridad, pulse *Más información* y luego *Ejecutar de todas formas*.
- **Linux o macOS:** `python3 bbs_app.py`. En Ubuntu o Debian, instale antes `python3-tk`.

Necesita Python 3.8 o superior. En Windows no hay que instalar nada más.

## Cómo usarla

1. Pulse un ejemplo o escriba `p`, `q`, la semilla `s` y `n`.
2. Pulse **Generar y probar**.
3. Mire los cuatro recuadros: verde, no se rechaza H₀; rojo, se rechaza H₀.
4. Abra las pestañas para ver la tabla de X y r, los cálculos y los gráficos.

| Dato | Condición | Ejemplos |
|---|---|---|
| `p`, `q` | Primos distintos que dejan residuo 3 al dividirlos para 4 | 7, 11, 19, 23, 499, 503, 1019, 2039 |
| `s` | Entero sin factores en común con `p` ni con `q` | 3, 13 |
| `n` | Cantidad de números, de 2 a 10 000 | 20, 100 |

Si un dato no sirve, el programa explica el motivo y sugiere los primos válidos más cercanos.

## Qué calcula

M = p·q  X₀ = s² mod M  Xᵢ = Xᵢ₋₁² mod M  rᵢ = Xᵢ / M

| Prueba | No se rechaza H₀ si |
|---|---|
| Medias | 0,5 − 1,96/√(12n) ≤ media ≤ 0,5 + 1,96/√(12n) |
| Varianza | χ²(0,025; n−1) / [12(n−1)] ≤ varianza ≤ χ²(0,975; n−1) / [12(n−1)] |
| Kolmogorov-Smirnov | D ≤ valor de la tabla (n ≤ 35) o D ≤ 1,36/√n (n > 35) |
| Corridas arriba y abajo | Z₀ entre −1,96 y 1,96 |

La salida r = X / M sirve para simulación, no para criptografía, porque muestra el estado completo del generador.

## Comprobación

`python -m unittest` compara los resultados con los ejemplos resueltos en clase.

## Autores

Fuertes Arraes Edson Daniel · Gutiérrez Ortega Génesis Adriana · Mendoza Párraga Andy Jhoel · Morales Sánchez Gary Alejandro · Nieves Sánchez Jimmy Samuel

Modelos Matemáticos y Simulación, 5.º Software B. Universidad Técnica Estatal de Quevedo, 2026.
