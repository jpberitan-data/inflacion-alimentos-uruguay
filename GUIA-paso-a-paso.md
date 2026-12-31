# Guía paso a paso (PC con Windows y Power BI Desktop)

Tiempo estimado: 20 a 30 minutos.

## 1. Preparar la carpeta

1. Copia la carpeta `tablero-inflacion` a la PC.
2. Crea `C:\TableroInflacionUY\` y copia adentro la carpeta `datos` con los 4 CSV. Tiene que quedar `C:\TableroInflacionUY\datos\dim_division.csv`.
   Si prefieres otra ubicación, después cambias el parámetro `CarpetaDatos` (paso 3).

## 2. Activar el formato de proyecto (una sola vez)

En Power BI Desktop: Archivo > Opciones y configuración > Opciones > Características en versión preliminar. Activa **Guardar como proyecto de Power BI (.pbip)**, **Almacenar el modelo semántico con formato TMDL** y **Almacenar informes con el formato PBIR**. Reinicia Power BI Desktop. En versiones recientes algunas de estas opciones ya vienen activadas o ya no aparecen: en ese caso no hace falta tocarlas.

## 3. Abrir y actualizar

1. Abre `pbip/TableroInflacionUY.pbip`.
2. Si tus datos no están en `C:\TableroInflacionUY\datos\`: Inicio > Transformar datos > Editar parámetros > `CarpetaDatos`. Pon tu ruta terminada en `\`.
3. Inicio > **Actualizar**. Los datos no viajan dentro del proyecto, así que hasta que actualices los visuales aparecen vacíos.
4. Comprueba las tarjetas de la página 1: 5,04% (general) y 4,97% (alimentos). Los demás valores para comprobar están en `docs/modelo-y-medidas.md`.

## 4. Revisar y pulir

El proyecto se generó a mano, fuera de Power BI Desktop, y no se pudo abrir para probarlo. Lo más sólido es el modelo (tablas, relaciones y medidas). Los visuales son una base. Revisa:

- Que el tema se haya aplicado: fondo gris claro y tarjetas blancas. Si no, aplícalo en Ver > Temas > Buscar temas > `tema/TemaInflacionUY.json`.
- Que las barras de las páginas 2 y 3 estén ordenadas de mayor a menor (menú … del visual > Ordenar eje).
- Que en las barras por división Alimentos se vea en verde oscuro. Si no: Formato > Barras > Colores > fx > Valor del campo > `Color barra división`.
- Formato de los ejes y etiquetas de datos a tu gusto.

## 5. Guardar como .pbix

Archivo > Guardar como > tipo **Archivo de Power BI (.pbix)**. Ese .pbix es el que muestras y del que sacas capturas.

## 6. Plan B: si el proyecto no abre

Si Power BI Desktop muestra un error al abrir el .pbip, arma el mismo tablero en un archivo nuevo:

1. Archivo nuevo > Obtener datos > Texto/CSV. Carga los 4 CSV.
2. En Power Query, para cada consulta: los códigos (`CodDivision`, `CodItem`, `CodGrupo`, etc.) como **Texto**, `Fecha` como **Fecha**, `Indice` y `Ponderacion` como **Número decimal**. Si el decimal se lee mal, usa Cambiar tipo > Usar configuración regional > Inglés (Estados Unidos).
3. Renombra las consultas: `Divisiones`, `ItemsIPC`, `IPC_Divisiones`, `IPC_Detalle`. Cerrar y aplicar.
4. Modelado > Nueva tabla, para el calendario:

```dax
Calendario =
VAR Base = CALENDAR ( DATE ( 2010, 1, 1 ), EOMONTH ( MAX ( IPC_Divisiones[Fecha] ), 0 ) )
RETURN
    ADDCOLUMNS (
        Base,
        "InicioMes", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
        "Año", YEAR ( [Date] ),
        "MesNum", MONTH ( [Date] ),
        "Mes", SWITCH ( MONTH ( [Date] ), 1, "ene", 2, "feb", 3, "mar", 4, "abr", 5, "may", 6, "jun", 7, "jul", 8, "ago", 9, "set", 10, "oct", 11, "nov", 12, "dic" ),
        "AñoMesNum", YEAR ( [Date] ) * 100 + MONTH ( [Date] )
    )
```

   Márcala como tabla de fechas (columna `Date`).
5. Nueva tabla `Medidas = ROW ( "x", 0 )` y oculta su columna.
6. Relaciones, en la vista de modelo: las 4 de `docs/modelo-y-medidas.md`.
7. Crea las medidas en la tabla `Medidas`, copiando el DAX de `docs/modelo-y-medidas.md`. Ojo con los nombres: algunas medidas usan otras, así que tienen que llamarse exactamente igual.
8. Aplica el tema y arma las 4 páginas siguiendo `docs/diseno-paginas.md`.
