# Inflación de alimentos en Uruguay · tablero en Power BI

Tablero de 4 páginas sobre el IPC de Uruguay, con foco en Alimentos y bebidas no alcohólicas. Datos oficiales del INE, de diciembre de 2010 a noviembre de 2026.

## La pregunta de negocio

¿Los alimentos suben más que el resto de la canasta? ¿Y qué rubros empujan la inflación en cada momento?

## Lo que muestran los datos (noviembre de 2026)

La inflación de alimentos (4,97%) quedó al nivel de la general (5,04%), pero Alimentos sigue siendo la división que más empuja la inflación: aporta 1,32 de los 5,04 puntos. No es lo que más sube, es lo que más pesa en la canasta (25,8%).

Dentro de alimentos, la carne explica más de la mitad de la suba y la fruta la frena.

## Vista previa

![Página Resumen](capturas/vista-previa-resumen.png)

> Vista previa aproximada de la página Resumen, dibujada con los datos reales del tablero. No es una captura de Power BI; las capturas reales se suman al guardar el .pbix.

## Páginas

Cada página tiene como título su conclusión, para que el tablero se lea como una historia.

1. **Los alimentos no suben más: pesan más:** inflación general y de alimentos, y la brecha entre las dos.
2. **Lo que más empuja no es lo que más sube:** puntos que aporta cada división a la inflación general.
3. **Adentro de alimentos, manda la carne:** aporte de cada clase y los productos que más subieron y bajaron.
4. **Todos los cortes vacunos subieron más de 11%:** suba de cada corte, contra pollo y cerdo.

## Diseño

Los tableros comparten una misma identidad visual: franja superior verde con mi monograma y la firma, acentos dorados sobre los indicadores, fondo cálido y tipografía Roboto. La jerarquía es simple: el número manda, los títulos de cada panel van en gris y las tablas tienen encabezados livianos. Los colores de las series (verde, dorado y violeta) se eligieron para distinguirse también con daltonismo.

- `tema/TemaJPBeritan.json`: tema de Power BI con la paleta, la tipografía y el estilo de tarjetas, tablas y ejes.
- `scripts/aplicar_marca.py`: aplica el tema, genera el fondo de cada página (con el logo de `tema/logo-jb-dorado.png`) y ajusta títulos y subtítulos.
- Roboto se ve solo si está instalada en la computadora donde se mira, también en Power BI web (es gratuita en Google Fonts). Sin ella, el tema pasa a Segoe UI o Arial, nunca a una letra con serifa.

## Parte de la serie «Kilos y pesos» (capítulo 2)

Seis tableros con datos públicos que desarman totales que parecen simples: ¿se vendió más, o se vendió más caro?

| Capítulo | Tablero | Pregunta |
|---|---|---|
| 1 | [Exportaciones de carne](https://github.com/jpberitan-data/exportaciones-carne-uruguay) | ¿El récord de 2025 fue de toneladas o de precio? |
| 2 | [Inflación de alimentos](https://github.com/jpberitan-data/inflacion-alimentos-uruguay) | ¿Qué empuja la inflación, y por qué la carne? |
| 3 | [Del puerto al súper](https://github.com/jpberitan-data/del-puerto-al-super) | Si afuera pagan más por la carne, ¿acá la pagamos más cara? |
| 4 | [Ventas de un comercio online](https://github.com/jpberitan-data/ventas-retail-online) | ¿Creció por más pedidos o por más ticket? |
| 5 | [Concentración de compradores](https://github.com/jpberitan-data/concentracion-de-compradores) | ¿Cuánto se depende de los clientes más grandes? |
| 6 | [Plantilla de precio, volumen y mezcla](https://github.com/jpberitan-data/plantilla-precio-volumen-mezcla) | ¿Cómo desarmar cualquier total en tres efectos? |

## Fuente

Instituto Nacional de Estadística (INE). Índice de Precios del Consumo, base octubre 2022 = 100, total país: https://www.gub.uy/instituto-nacional-estadistica/datos-y-estadisticas/estadisticas/series-historicas-ipc-base-octubre-2022100

1. Índice por división, grupo, clase, subclase y producto, con ponderaciones (desde octubre de 2022).
2. Índice por división empalmado a base 2022 (desde 2010).
3. Índice general con las variaciones que publica el INE (usado para validar).

Descargados el 18 de diciembre de 2026.

## Modelo

Esquema estrella doble: dos tablas de hechos que comparten el calendario, cada una con su dimensión.

| Tabla | Contenido |
|---|---|
| `Calendario` | Tabla de fechas en DAX, de 2010 al último mes con datos |
| `Divisiones` | Índice general y las 13 divisiones de la canasta, con su ponderación |
| `ItemsIPC` | Jerarquía completa (división, grupo, clase, subclase, producto), 668 ítems |
| `IPC_Divisiones` | Índice mensual por división, dic-2010 a nov-2026 |
| `IPC_Detalle` | Índice mensual de los 668 ítems, oct-2022 a nov-2026 |

Las 30 medidas, explicadas una por una, están en [`docs/modelo-y-medidas.md`](docs/modelo-y-medidas.md).

## Medida DAX destacada

La incidencia: cuántos puntos de la inflación general aporta cada división. Pondera la suba de cada división por su peso en la canasta y la expresa sobre el índice general de hace 12 meses. La suma de todas las divisiones da exactamente la inflación general.

```dax
Incidencia interanual (pp) =
VAR F = MAX ( IPC_Divisiones[Fecha] )
RETURN
    IF (
        F >= DATE ( 2023, 10, 1 ),
        SUMX (
            FILTER ( VALUES ( Divisiones[CodDivision] ), Divisiones[CodDivision] <> "00" ),
            VAR Pond = CALCULATE ( MAX ( Divisiones[Ponderacion] ) )
            VAR Act = CALCULATE ( [Índice] )
            VAR Ant = CALCULATE ( [Índice], DATEADD ( Calendario[Date], -12, MONTH ) )
            VAR GenAnt = CALCULATE ( [Índice], DATEADD ( Calendario[Date], -12, MONTH ), REMOVEFILTERS ( Divisiones ), Divisiones[CodDivision] = "00" )
            RETURN
                DIVIDE ( Pond * ( Act - Ant ), GenAnt ) * 100
        )
    )
```

Queda en blanco antes de octubre de 2023 a propósito: necesita 12 meses dentro de la canasta base 2022.

## Limpieza y validación

- Las planillas del INE vienen en formato ancho (un mes por columna). Se pasaron a formato largo, una fila por mes y serie.
- Se armó un código único por ítem y se quitaron los espacios de relleno de los códigos. Quedan 1 índice general, 13 divisiones, 42 grupos, 94 clases, 151 subclases y 367 productos, sin repetidos.
- Transporte en febrero de 2026 tiene un valor distinto en dos archivos del INE. Se usó el del archivo detallado, porque es el que reproduce el índice general publicado.
- Las variaciones calculadas coinciden con las que publica el INE en 180 meses (diferencia máxima de 0,005 puntos).
- La suma ponderada de las 13 divisiones reproduce el índice general en los 50 meses de la base 2022.

## Qué hay en el repositorio

| Carpeta / archivo | Para qué |
|---|---|
| `datos/` | Los 4 CSV limpios que lee el tablero |
| `pbip/` | Proyecto de Power BI en formato PBIP (modelo TMDL + informe PBIR) |
| `scripts/clean.py` | De los Excel del INE a los CSV, con los controles de validación |
| `scripts/build_pbip.py` | Genera el proyecto `pbip` (después se corre `aplicar_marca.py`) |
| `docs/` | Modelo, todas las medidas DAX, valores para comprobar y diseño de cada página |
| `tema/` | Tema de Power BI (`TemaJPBeritan.json`) |
| `GUIA-paso-a-paso.md` | Cómo abrirlo y actualizarlo |

## Cómo abrirlo

1. Descargá el repositorio (botón **Code > Download ZIP**) y descomprimilo.
2. Copiá la carpeta `datos` a `C:\TableroInflacionUY\datos\`, o cambiá el parámetro `CarpetaDatos` en Power Query por tu ruta (terminada en `\`).
3. Abrí `pbip/TableroInflacionUY.pbip` con Power BI Desktop (Windows) y actualizá.

Para sumar meses nuevos: bajá de nuevo los tres Excel del INE y corré `python scripts/clean.py <carpeta_xlsx> datos`. El paso a paso completo está en [`GUIA-paso-a-paso.md`](GUIA-paso-a-paso.md).

---

Hecho por Juan Pablo Beritán, analista de datos · [LinkedIn](https://www.linkedin.com/in/jpberitan-data/)
