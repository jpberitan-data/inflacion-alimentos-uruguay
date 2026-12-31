# Diseño de las 4 páginas

Páginas de 1280 × 720 con fondo cálido `#FFFAF4` y una franja verde arriba, con el monograma, la firma y la conclusión de la página como título. Los visuales van en paneles blancos con borde fino; las tarjetas llevan un filo dorado.

- **Colores:** Verde `#0F3828` para Alimentos y la carne, dorado `#C7AB6E` para el índice general y beige `#E3D5BA` para el resto de las divisiones.
- **Letra:** Roboto. Donde no está instalada, Segoe UI o Arial.
- **Tema:** `tema/TemaJPBeritan.json`.
- **Cómo se genera:** `scripts/build_pbip.py` arma el informe y `scripts/aplicar_marca.py` le pone el tema y los fondos.

## Página 1: Los alimentos no suben más: pesan más

| Visual | Título | Qué muestra |
| --- | --- | --- |
| Tarjeta | Fuente y último dato | `Último dato (texto)` |
| Tarjeta | Inflación general (12 meses) | `Var interanual General %` |
| Tarjeta | Inflación de alimentos (12 meses) | `Var interanual Alimentos %` |
| Tarjeta | Brecha alimentos - general (pp) | `Brecha alimentos vs general (pp)` |
| Tarjeta | Alimentos en lo que va del año | `Acumulado año Alimentos %` |
| Líneas | Inflación interanual: alimentos vs general (2011-2026) | `InicioMes`, `Var interanual Alimentos %`, `Var interanual General %` |
| Columnas | Brecha a fin de cada año (pp) | `Año`, `Brecha alimentos vs general (pp)` |
| Texto | Lo que muestran los datos | Los alimentos no suben más que el resto: pesan más. En noviembre de 2026 la inflación de alimentos (4,97%) quedó al nivel de la general (5,04%), después de estar por encima casi todo el período: lo hizo en 117 de los 180 meses desde diciembre de 2011. |

## Página 2: Lo que más empuja no es lo que más sube

| Visual | Título | Qué muestra |
| --- | --- | --- |
| Barras | Puntos de la inflación interanual que aporta cada división | `DivisionCorta`, `Incidencia interanual (pp)` |
| Barras | Inflación interanual de cada división | `DivisionCorta`, `Var interanual división %` |
| Tarjeta | Puntos que aporta Alimentos | `Incidencia Alimentos (pp)` |
| Tarjeta | Parte que explica Alimentos | `Peso de Alimentos en la inflación %` |
| Texto | Lectura | Alimentos aporta 1,32 de los 5,04 puntos: es la división que más empuja, aunque su suba no sea la más alta. Transporte (7,7%) y Restaurantes (7,5%) suben más, pero pesan menos en la canasta. |

## Página 3: Adentro de alimentos, manda la carne

| Visual | Título | Qué muestra |
| --- | --- | --- |
| Barras | Puntos de la inflación de alimentos que aporta cada clase | `Nombre`, `Incidencia clase (pp)` |
| Tabla | Productos: suba en 12 meses y aporte (pp) | `Nombre`, `Var interanual producto %`, `Incidencia producto (pp)` |
| Líneas | Suba acumulada desde octubre 2022 | `InicioMes`, `Var desde oct-2022 Alimentos %`, `Var desde oct-2022 General %` |

## Página 4: Todos los cortes vacunos subieron más de 11%

| Visual | Título | Qué muestra |
| --- | --- | --- |
| Tarjeta | Fuente y último dato | `Último dato (texto)` |
| Tarjeta | Puntos de la suba de alimentos que aporta la carne | `Incidencia carne en alimentos (pp)` |
| Tarjeta | Parte de la suba de alimentos que explica la carne | `Parte de la carne en alimentos %` |
| Barras | Carne vacuna: suba de cada corte en 12 meses | `Nombre`, `Var interanual corte vacuno %` |
| Barras | Pollo y cerdo: suba en 12 meses | `Nombre`, `Var interanual pollo y cerdo %` |
| Texto | Lo que muestran los datos | La carne aporta 2,84 de los 4,97 puntos de la suba de alimentos. Todos los cortes vacunos subieron entre 11,7% y 29,6%, mientras el pollo entero subió 1,4%. La pregunta que sigue: ¿tiene que ver con el récord de precio de exportación? Está en el tablero del-puerto-al-super. |
