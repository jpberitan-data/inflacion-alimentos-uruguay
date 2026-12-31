# Diseño del tablero (3 páginas, 16:9, 1280 × 720)

Estética Power BI: fondo de página gris claro (#F3F2F1), visuales en tarjetas blancas con sombra suave y letra Segoe UI. Alimentos va siempre en azul Power BI (#118DFF) y el índice general en gris (#605E5C). En las barras por división, Alimentos se resalta en verde (#0F3828) sobre beige (#E3D5BA) con la medida `Color barra división`. Todo esto está en el tema `tema/TemaInflacionUY.json`.

## Mensaje principal

En noviembre de 2026 la inflación de alimentos (4,97%) quedó al nivel de la general (5,04%). Aun así, Alimentos es la división que más empuja la inflación: aporta 1,32 de los 5,04 puntos, más o menos una cuarta parte. Dentro de alimentos, la carne explica más de la mitad de la suba (2,84 de 4,97 puntos) y la fruta la frena (−0,88 puntos).

## Página 1 · Resumen

| Zona | Visual | Contenido |
| --- | --- | --- |
| Arriba a la izquierda | Cuadro de texto | Título: "Inflación de alimentos en Uruguay" |
| Arriba a la derecha | Tarjeta | `Último dato (texto)`: "IPC Uruguay, INE · último dato: noviembre 2026" |
| Fila de 4 tarjetas | Tarjeta | Inflación general 12 meses (5,04%) · Inflación de alimentos 12 meses (4,97%) · Brecha (-0,07 pp) · Alimentos en lo que va del año (5,35%) |
| Centro e izquierda | Gráfico de líneas | Eje Calendario[InicioMes], valores Var interanual Alimentos % y Var interanual General %. De 2011 a 2026. Se ve el pico de alimentos de mayo 2020 (19,3%) y el cruce de 2026. |
| Derecha arriba | Columnas | Brecha a fin de cada año (pp), por Calendario[Año] |
| Derecha abajo | Cuadro de texto | Lectura: alimentos estuvo por encima de la general en 117 de 180 meses desde dic-2011; en 2026 pasó por debajo (de marzo a noviembre). |

## Página 2 · Qué empuja la inflación

| Zona | Visual | Contenido |
| --- | --- | --- |
| Izquierda | Barras horizontales, orden descendente | Incidencia interanual (pp) por Divisiones[DivisionCorta]. Alimentos 1,32 · Transporte 0,82 · Restaurantes 0,67 · Vivienda 0,58 … Ropa −0,10. |
| Derecha arriba | Barras horizontales | Var interanual % por división (Transporte 7,7%, Restaurantes 7,5% … Ropa −4,4%) |
| Derecha centro | 2 tarjetas | Puntos que aporta Alimentos (1,32) · Parte de la inflación que explica Alimentos (26%) |
| Derecha abajo | Cuadro de texto | Alimentos no es lo que más sube, pero es lo que más pesa en la canasta (25,8%). |

## Página 3 · Alimentos en detalle

| Zona | Visual | Contenido |
| --- | --- | --- |
| Izquierda arriba | Barras horizontales | Incidencia clase (pp) por ItemsIPC[Nombre]: Carne 2,84 · Hortalizas 1,31 · Cereales 0,81 … Frutas −0,88 |
| Izquierda abajo | Líneas | Suba acumulada desde oct-2022: alimentos 23,0% contra general 20,2% |
| Derecha | Tabla, ordenada por aporte | Producto · suba 12 meses · aporte (pp). Arriba: asado de tira (+20,5%), carne picada (+11,7%), tomates (+55,6%), morrones (+54,9%), nalga (+14,3%). Abajo: manzanas (−19,1%), mandarinas, peras, limones, arroz (−7,4%). |

## Ideas opcionales para pulir

- Formato condicional en la tabla de productos (barras de datos sobre el aporte, verde/rojo).
- Segmentador de año en la página 1 para que la línea se pueda acotar.
- Tooltip con Var mensual % al pasar el mouse sobre la línea.
