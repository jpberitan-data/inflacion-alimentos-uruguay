# Modelo de datos y medidas DAX

## Tablas

| Tabla | Tipo | Origen | Filas | Para qué sirve |
| --- | --- | --- | --- | --- |
| Calendario | Dimensión (marcada como tabla de fechas) | DAX: `CALENDAR(1/1/2010, fin del último mes con datos)` | 6.178 días | Eje de tiempo y cálculos interanuales (`DATEADD`). Columnas: Date, InicioMes, Año, Mes (ordenado por MesNum), AñoMesNum. |
| Divisiones | Dimensión | `dim_division.csv` | 14 | Índice general (00) y las 13 divisiones COICOP con su ponderación. |
| ItemsIPC | Dimensión | `dim_item_ipc.csv` | 668 | Jerarquía completa: división, grupo, clase, subclase y producto, con ponderación, nombre corto y la marca EsAlimentos. |
| IPC_Divisiones | Hechos | `ipc_divisiones_2010.csv` | 2.688 | Índice mensual del general y de cada división, dic-2010 a nov-2026. |
| IPC_Detalle | Hechos | `ipc_detalle_2022.csv` | 33.400 | Índice mensual de los 668 ítems, oct-2022 a nov-2026. |
| Medidas | Tabla de medidas | DAX `ROW("x", 0)` (columna oculta) | 1 | Guarda las 30 medidas, ordenadas en carpetas. |

## Relaciones (todas muchos a uno, filtro en una dirección)

- IPC_Divisiones[Fecha] → Calendario[Date]
- IPC_Detalle[Fecha] → Calendario[Date]
- IPC_Divisiones[CodDivision] → Divisiones[CodDivision]
- IPC_Detalle[CodItem] → ItemsIPC[CodItem]

Es un esquema estrella doble: las dos tablas de hechos comparten Calendario y cada una tiene su dimensión de producto. Las columnas de clave en las tablas de hechos están ocultas para que en los visuales se use siempre la dimensión.

## Parámetro de Power Query

`CarpetaDatos` = `C:\TableroInflacionUY\datos\`. Las cuatro consultas leen los CSV desde esa carpeta (UTF-8, separador coma, cultura en-US para que el punto decimal y las fechas ISO se lean bien). Si pones los datos en otro lado, cambias solo este parámetro (Inicio > Transformar datos > Editar parámetros). Tiene que terminar en `\`.

## Lógica de las medidas

- **Índice** devuelve el índice del último mes del período que está en contexto. Por eso un visual por año muestra diciembre (o el último mes disponible) y una tarjeta sin filtros muestra noviembre de 2026.
- Las variaciones se calculan contra el mismo índice desplazado con `DATEADD` sobre Calendario. Coinciden con las que publica el INE: diferencia máxima de 0,005 puntos en 180 meses.
- **Incidencia** = ponderación × (índice hoy − índice hace 12 meses) / índice general hace 12 meses × 100. Como el IPC es tipo Laspeyres (verificado: la suma ponderada de las divisiones reproduce el índice general con un error menor a 0,001), la suma de las incidencias da exactamente la inflación general (5,04 en nov-2026). Solo vale desde oct-2023, porque necesita 12 meses dentro de la canasta base 2022. Antes la medida queda en blanco a propósito.
- La **incidencia dentro de alimentos** usa la misma fórmula pero contra el índice de la división Alimentos y bebidas no alcohólicas. Las 15 clases suman 4,97, que es la inflación interanual de alimentos.
- Las medidas por clase y por producto fuerzan el nivel con `KEEPFILTERS`. Así no se mezclan niveles de la jerarquía aunque el visual use la columna Nombre.

## Valores para comprobar después de actualizar (nov-2026)

| Medida | Valor esperado |
| --- | --- |
| Var interanual General % | 5,04% |
| Var interanual Alimentos % | 4,97% |
| Brecha alimentos vs general (pp) | -0,07 |
| Var mensual General % / Alimentos % | 0,30% / 0,26% |
| Acumulado año General % / Alimentos % | 5,14% / 5,35% |
| Var desde oct-2022 General % / Alimentos % | 20,19% / 23,00% |
| Incidencia Alimentos (pp) | 1,32 |
| Incidencia interanual (pp) sin filtros (suma de divisiones) | 5,04 |
| Incidencia clase (pp), Carne y derivados | 2,84 |

Si alguno no coincide, el problema está en la carga de los CSV (tipo de dato o separador decimal), no en el DAX.

## Todas las medidas

### Carpeta: Base

**Índice** — Índice (base oct-2022 = 100) de la división en contexto, último mes del período filtrado. Formato: `0.00`.

```dax
VAR UltFecha = MAX ( IPC_Divisiones[Fecha] )
RETURN
    IF (
        HASONEVALUE ( Divisiones[CodDivision] ),
        CALCULATE ( SUM ( IPC_Divisiones[Indice] ), IPC_Divisiones[Fecha] = UltFecha )
    )
```

### Carpeta: Variaciones

**Var mensual %** — Variación contra el mes anterior. Formato: `0.00%`.

```dax
VAR Act = [Índice]
VAR Ant = CALCULATE ( [Índice], DATEADD ( Calendario[Date], -1, MONTH ) )
RETURN
    IF ( NOT ISBLANK ( Act ) && NOT ISBLANK ( Ant ), DIVIDE ( Act, Ant ) - 1 )
```

**Var interanual %** — Variación contra el mismo mes del año anterior (12 meses). Formato: `0.00%`.

```dax
VAR Act = [Índice]
VAR Ant = CALCULATE ( [Índice], DATEADD ( Calendario[Date], -12, MONTH ) )
RETURN
    IF ( NOT ISBLANK ( Act ) && NOT ISBLANK ( Ant ), DIVIDE ( Act, Ant ) - 1 )
```

**Acumulado año %** — Variación desde diciembre del año anterior. Formato: `0.00%`.

```dax
VAR UltFecha = MAX ( IPC_Divisiones[Fecha] )
VAR DicAnterior = DATE ( YEAR ( UltFecha ) - 1, 12, 1 )
VAR Act = [Índice]
VAR Base = CALCULATE ( [Índice], REMOVEFILTERS ( Calendario ), IPC_Divisiones[Fecha] = DicAnterior )
RETURN
    IF ( NOT ISBLANK ( Act ) && NOT ISBLANK ( Base ), DIVIDE ( Act, Base ) - 1 )
```

**Var desde oct-2022 %** — Variación acumulada desde la base del IPC (octubre 2022). Antes de ese mes queda en blanco. Formato: `0.00%`.

```dax
VAR Act = [Índice]
VAR Base = CALCULATE ( [Índice], REMOVEFILTERS ( Calendario ), IPC_Divisiones[Fecha] = DATE ( 2022, 10, 1 ) )
RETURN
    IF (
        MAX ( IPC_Divisiones[Fecha] ) >= DATE ( 2022, 10, 1 ) && NOT ISBLANK ( Act ) && NOT ISBLANK ( Base ),
        DIVIDE ( Act, Base ) - 1
    )
```

### Carpeta: Alimentos vs general

**Var interanual General %** Formato: `0.00%`.

```dax
CALCULATE ( [Var interanual %], Divisiones[CodDivision] = "00" )
```

**Var mensual General %** Formato: `0.00%`.

```dax
CALCULATE ( [Var mensual %], Divisiones[CodDivision] = "00" )
```

**Acumulado año General %** Formato: `0.00%`.

```dax
CALCULATE ( [Acumulado año %], Divisiones[CodDivision] = "00" )
```

**Var desde oct-2022 General %** Formato: `0.00%`.

```dax
CALCULATE ( [Var desde oct-2022 %], Divisiones[CodDivision] = "00" )
```

**Var interanual Alimentos %** Formato: `0.00%`.

```dax
CALCULATE ( [Var interanual %], Divisiones[CodDivision] = "01" )
```

**Var mensual Alimentos %** Formato: `0.00%`.

```dax
CALCULATE ( [Var mensual %], Divisiones[CodDivision] = "01" )
```

**Acumulado año Alimentos %** Formato: `0.00%`.

```dax
CALCULATE ( [Acumulado año %], Divisiones[CodDivision] = "01" )
```

**Var desde oct-2022 Alimentos %** Formato: `0.00%`.

```dax
CALCULATE ( [Var desde oct-2022 %], Divisiones[CodDivision] = "01" )
```

**Brecha alimentos vs general (pp)** — Diferencia en puntos porcentuales entre la inflación interanual de alimentos y la general. Formato: `+0.00;-0.00;0.00`.

```dax
VAR A = [Var interanual Alimentos %]
VAR G = [Var interanual General %]
RETURN
    IF ( NOT ISBLANK ( A ) && NOT ISBLANK ( G ), ( A - G ) * 100 )
```

### Carpeta: Incidencias

**Incidencia interanual (pp)** — Puntos de la inflación interanual general que aporta cada división. Suma de divisiones = inflación general. Válida desde oct-2023 (necesita 12 meses dentro de la base 2022). Formato: `0.00`.

```dax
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

**Incidencia Alimentos (pp)** Formato: `0.00`.

```dax
CALCULATE ( [Incidencia interanual (pp)], Divisiones[CodDivision] = "01" )
```

**Peso de Alimentos en la inflación %** Formato: `0%`.

```dax
DIVIDE ( [Incidencia Alimentos (pp)], CALCULATE ( [Incidencia interanual (pp)], REMOVEFILTERS ( Divisiones ) ) )
```

**Var interanual división %** — Suba en 12 meses de cada división. El índice general queda en blanco para no mezclarlo en el ranking. Formato: `0.00%`.

```dax
IF ( SELECTEDVALUE ( Divisiones[CodDivision] ) <> "00", [Var interanual %] )
```

### Carpeta: Formato

**Color barra división** — Verde para Alimentos, beige para el resto.

```dax
IF ( SELECTEDVALUE ( Divisiones[CodDivision] ) = "01", "#0F3828", "#E3D5BA" )
```

### Carpeta: Detalle alimentos

**Índice ítem** Formato: `0.00`.

```dax
VAR UltFecha = MAX ( IPC_Detalle[Fecha] )
RETURN
    IF (
        HASONEVALUE ( ItemsIPC[CodItem] ),
        CALCULATE ( SUM ( IPC_Detalle[Indice] ), IPC_Detalle[Fecha] = UltFecha )
    )
```

**Var interanual ítem %** Formato: `0.00%`.

```dax
VAR Act = [Índice ítem]
VAR Ant = CALCULATE ( [Índice ítem], DATEADD ( Calendario[Date], -12, MONTH ) )
RETURN
    IF ( NOT ISBLANK ( Act ) && NOT ISBLANK ( Ant ), DIVIDE ( Act, Ant ) - 1 )
```

**Incidencia en alimentos (pp)** — Puntos de la inflación interanual de Alimentos y bebidas no alcohólicas que aporta cada ítem. Usar siempre con un solo nivel (ver medidas por clase y por producto). Formato: `0.00`.

```dax
VAR F = MAX ( IPC_Detalle[Fecha] )
VAR PondAlim = CALCULATE ( MAX ( ItemsIPC[Ponderacion] ), REMOVEFILTERS ( ItemsIPC ), ItemsIPC[CodItem] = "01" )
VAR AlimAnt = CALCULATE ( [Índice ítem], DATEADD ( Calendario[Date], -12, MONTH ), REMOVEFILTERS ( ItemsIPC ), ItemsIPC[CodItem] = "01" )
RETURN
    IF (
        F >= DATE ( 2023, 10, 1 ),
        SUMX (
            VALUES ( ItemsIPC[CodItem] ),
            VAR Pond = CALCULATE ( MAX ( ItemsIPC[Ponderacion] ) )
            VAR Act = CALCULATE ( [Índice ítem] )
            VAR Ant = CALCULATE ( [Índice ítem], DATEADD ( Calendario[Date], -12, MONTH ) )
            RETURN
                DIVIDE ( Pond * ( Act - Ant ), PondAlim * AlimAnt ) * 100
        )
    )
```

**Incidencia clase (pp)** — Incidencia de las 15 clases de la división Alimentos y bebidas no alcohólicas. Suman la inflación interanual de alimentos. Formato: `0.00`.

```dax
CALCULATE (
    [Incidencia en alimentos (pp)],
    KEEPFILTERS ( ItemsIPC[Nivel] = "Clase" ),
    KEEPFILTERS ( ItemsIPC[EsAlimentos] = TRUE () )
)
```

**Incidencia producto (pp)** Formato: `0.00`.

```dax
CALCULATE (
    [Incidencia en alimentos (pp)],
    KEEPFILTERS ( ItemsIPC[Nivel] = "Producto" ),
    KEEPFILTERS ( ItemsIPC[EsAlimentos] = TRUE () )
)
```

**Var interanual producto %** Formato: `0.00%`.

```dax
VAR Prod =
    CALCULATETABLE (
        VALUES ( ItemsIPC[CodItem] ),
        KEEPFILTERS ( ItemsIPC[Nivel] = "Producto" ),
        KEEPFILTERS ( ItemsIPC[EsAlimentos] = TRUE () )
    )
RETURN
    IF ( COUNTROWS ( Prod ) = 1, CALCULATE ( [Var interanual ítem %], Prod ) )
```

### Carpeta: Textos

**Último dato (texto)**

```dax
VAR F = CALCULATE ( MAX ( IPC_Divisiones[Fecha] ), REMOVEFILTERS ( Calendario ) )
VAR NombreMes = SWITCH ( MONTH ( F ), 1, "enero", 2, "febrero", 3, "marzo", 4, "abril", 5, "mayo", 6, "junio", 7, "julio", 8, "agosto", 9, "setiembre", 10, "octubre", 11, "noviembre", 12, "diciembre" )
RETURN
    "IPC Uruguay, INE · último dato: " & NombreMes & " " & YEAR ( F )
```

## Medidas de la historia (serie «Kilos y pesos»)

Se sumaron para las páginas con título-conclusión.

**Var interanual corte vacuno %**

```dax
Var interanual corte vacuno % =
IF (
    SELECTEDVALUE ( ItemsIPC[CodItem] ) IN { "01122101", "01122102", "01122103", "01122104", "01122105", "01122106", "01122107", "01122108", "01122109", "01122110", "01122111", "01122112", "01122113" },
    [Var interanual producto %]
)
```

**Var interanual pollo y cerdo %**

```dax
Var interanual pollo y cerdo % =
IF (
    SELECTEDVALUE ( ItemsIPC[CodItem] ) IN { "01122201", "01122202", "01122401", "01122402", "01122403" },
    [Var interanual producto %]
)
```

**Incidencia carne en alimentos (pp)**

```dax
Incidencia carne en alimentos (pp) =
CALCULATE ( [Incidencia en alimentos (pp)], ItemsIPC[CodItem] = "0112" )
```

**Parte de la carne en alimentos %**

```dax
Parte de la carne en alimentos % =
DIVIDE ( [Incidencia carne en alimentos (pp)], CALCULATE ( [Var interanual %], Divisiones[CodDivision] = "01" ) * 100 )
```

