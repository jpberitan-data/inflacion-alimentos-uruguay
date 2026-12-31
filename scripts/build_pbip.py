import os, json, uuid, sys, hashlib
OUT = sys.argv[1]
NAME = 'TableroInflacionUY'
SM = f'{OUT}/{NAME}.SemanticModel'; RP = f'{OUT}/{NAME}.Report'
def g(): return str(uuid.uuid4())
def hx(s): return hashlib.md5(s.encode()).hexdigest()[:20]
def w(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(txt)
def wj(path, obj): w(path, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
T = '\t'

# ---------------- semantic model ----------------
wj(f'{SM}/definition.pbism', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.0", "settings": {}})
wj(f'{SM}/.platform', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": "SemanticModel", "displayName": NAME}, "config": {"version": "2.0", "logicalId": g()}})
w(f'{SM}/definition/database.tmdl', 'database\n\tcompatibilityLevel: 1567\n\n')
tables = ['Calendario', 'Divisiones', 'ItemsIPC', 'IPC_Divisiones', 'IPC_Detalle', 'Medidas']
w(f'{SM}/definition/model.tmdl', 'model Model\n\tculture: es-ES\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: es-UY\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n'
  + 'annotation PBI_QueryOrder = ["CarpetaDatos","Divisiones","ItemsIPC","IPC_Divisiones","IPC_Detalle"]\n\n'
  + ''.join(f'ref table {t}\n' for t in tables) + '\n')
w(f'{SM}/definition/expressions.tmdl',
  'expression CarpetaDatos = "C:\\TableroInflacionUY\\datos\\" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
  f'\tlineageTag: {g()}\n\n\tannotation PBI_NavigationStepName = Navegación\n\n\tannotation PBI_ResultType = Text\n\n')

def col(name, dtype, src, summ='none', fmt=None, hidden=False, sortby=None, calc=False, key=False):
    s = f"\tcolumn '{name}'\n\t\tdataType: {dtype}\n"
    if key: s += '\t\tisKey\n'
    if hidden: s += '\t\tisHidden\n'
    if fmt: s += f'\t\tformatString: {fmt}\n'
    s += f'\t\tlineageTag: {g()}\n\t\tsummarizeBy: {summ}\n'
    if calc: s += '\t\tisNameInferred\n'
    s += f'\t\tsourceColumn: {src}\n'
    if sortby: s += f"\t\tsortByColumn: '{sortby}'\n"
    s += '\n\t\tannotation SummarizationSetBy = Automatic\n\n'
    return s

def mpart(tname, fname, ncols, types):
    tl = ', '.join('{"%s", %s}' % (c, t) for c, t in types)
    lines = ['let',
             f'    Origen = Csv.Document(File.Contents(CarpetaDatos & "{fname}"), [Delimiter = ",", Columns = {ncols}, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
             '    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),',
             f'    Tipos = Table.TransformColumnTypes(Encabezados, {{{tl}}}, "en-US")',
             'in', '    Tipos']
    return f"\tpartition {tname} = m\n\t\tmode: import\n\t\tsource =\n" + ''.join(f'\t\t\t\t{l}\n' for l in lines) + '\n\tannotation PBI_ResultType = Table\n\n'

def table(name, body, hidden=False):
    return f"table {name}\n" + ('\tisHidden\n' if hidden else '') + f"\tlineageTag: {g()}\n\n" + body

TXT, NUM, INT, DATE, LOG = 'type text', 'type number', 'Int64.Type', 'type date', 'type logical'
SQL = {'type text': 'string', 'type number': 'double', 'Int64.Type': 'int64', 'type date': 'dateTime', 'type logical': 'boolean'}
def csv_table(name, fname, cols, hidden_cols=(), fmts={}, summ={}, hidden=False, extra_cols=''):
    body = ''
    for c, t in cols:
        body += col(c, SQL[t], c, summ=summ.get(c, 'none'), fmt=fmts.get(c, 'Short Date' if t == DATE else None), hidden=(c in hidden_cols))
    body += extra_cols
    body += mpart(name, fname, len(cols), cols)
    w(f'{SM}/definition/tables/{name}.tmdl', table(name, body, hidden))

csv_table('Divisiones', 'dim_division.csv', [('CodDivision', TXT), ('Division', TXT), ('DivisionCorta', TXT), ('Ponderacion', NUM), ('Orden', INT), ('EsAlimentos', LOG)], fmts={'Ponderacion': '0.0000'})
csv_table('ItemsIPC', 'dim_item_ipc.csv', [('CodItem', TXT), ('Nivel', TXT), ('NivelNum', INT), ('Descripcion', TXT), ('Ponderacion', NUM), ('CodDivision', TXT), ('CodGrupo', TXT), ('CodClase', TXT), ('CodSubclase', TXT), ('CodProducto', TXT), ('Nombre', TXT), ('EsAlimentos', LOG)], fmts={'Ponderacion': '0.000000'})
csv_table('IPC_Divisiones', 'ipc_divisiones_2010.csv', [('Fecha', DATE), ('CodDivision', TXT), ('Indice', NUM)], hidden_cols=('Fecha', 'CodDivision'), fmts={'Indice': '0.00'})
csv_table('IPC_Detalle', 'ipc_detalle_2022.csv', [('Fecha', DATE), ('CodItem', TXT), ('Indice', NUM)], hidden_cols=('Fecha', 'CodItem'), fmts={'Indice': '0.00'})

# Calendario (tabla calculada DAX, diaria, hasta el último mes con datos: si sigue de largo, DATEADD no corre los 12 meses y las variaciones dan 0)
cal_src = '''VAR Base = CALENDAR ( DATE ( 2010, 1, 1 ), EOMONTH ( MAX ( IPC_Divisiones[Fecha] ), 0 ) )
RETURN
    ADDCOLUMNS (
        Base,
        "InicioMes", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
        "Año", YEAR ( [Date] ),
        "MesNum", MONTH ( [Date] ),
        "Mes", SWITCH ( MONTH ( [Date] ), 1, "ene", 2, "feb", 3, "mar", 4, "abr", 5, "may", 6, "jun", 7, "jul", 8, "ago", 9, "set", 10, "oct", 11, "nov", 12, "dic" ),
        "AñoMesNum", YEAR ( [Date] ) * 100 + MONTH ( [Date] )
    )'''
body = col('Date', 'dateTime', '[Date]', fmt='Short Date', calc=True, key=True)
body = body.replace("column 'Date'", "column 'Date'")
body += col('InicioMes', 'dateTime', '[InicioMes]', fmt='mmm yyyy', calc=True)
body += col('Año', 'int64', '[Año]', calc=True, fmt='0')
body += col('MesNum', 'int64', '[MesNum]', calc=True, hidden=True)
body += col('Mes', 'string', '[Mes]', calc=True, sortby='MesNum')
body += col('AñoMesNum', 'int64', '[AñoMesNum]', calc=True, hidden=True)
body += "\tpartition Calendario = calculated\n\t\tmode: import\n\t\tsource =\n" + ''.join(f'\t\t\t\t{l}\n' for l in cal_src.split('\n')) + '\n'
w(f'{SM}/definition/tables/Calendario.tmdl', f"table Calendario\n\tdataCategory: Time\n\tlineageTag: {g()}\n\n" + body)

# ---------------- measures ----------------
M = []  # (name, folder, fmt, dax, description)
def m(name, folder, fmt, dax, desc=''): M.append((name, folder, fmt, dax.strip('\n'), desc))
m('Índice', 'Base', '0.00', '''
VAR UltFecha = MAX ( IPC_Divisiones[Fecha] )
RETURN
    IF (
        HASONEVALUE ( Divisiones[CodDivision] ),
        CALCULATE ( SUM ( IPC_Divisiones[Indice] ), IPC_Divisiones[Fecha] = UltFecha )
    )''', 'Índice (base oct-2022 = 100) de la división en contexto, último mes del período filtrado.')
m('Var mensual %', 'Variaciones', '0.00%', '''
VAR Act = [Índice]
VAR Ant = CALCULATE ( [Índice], DATEADD ( Calendario[Date], -1, MONTH ) )
RETURN
    IF ( NOT ISBLANK ( Act ) && NOT ISBLANK ( Ant ), DIVIDE ( Act, Ant ) - 1 )''', 'Variación contra el mes anterior.')
m('Var interanual %', 'Variaciones', '0.00%', '''
VAR Act = [Índice]
VAR Ant = CALCULATE ( [Índice], DATEADD ( Calendario[Date], -12, MONTH ) )
RETURN
    IF ( NOT ISBLANK ( Act ) && NOT ISBLANK ( Ant ), DIVIDE ( Act, Ant ) - 1 )''', 'Variación contra el mismo mes del año anterior (12 meses).')
m('Acumulado año %', 'Variaciones', '0.00%', '''
VAR UltFecha = MAX ( IPC_Divisiones[Fecha] )
VAR DicAnterior = DATE ( YEAR ( UltFecha ) - 1, 12, 1 )
VAR Act = [Índice]
VAR Base = CALCULATE ( [Índice], REMOVEFILTERS ( Calendario ), IPC_Divisiones[Fecha] = DicAnterior )
RETURN
    IF ( NOT ISBLANK ( Act ) && NOT ISBLANK ( Base ), DIVIDE ( Act, Base ) - 1 )''', 'Variación desde diciembre del año anterior.')
m('Var desde oct-2022 %', 'Variaciones', '0.00%', '''
VAR Act = [Índice]
VAR Base = CALCULATE ( [Índice], REMOVEFILTERS ( Calendario ), IPC_Divisiones[Fecha] = DATE ( 2022, 10, 1 ) )
RETURN
    IF (
        MAX ( IPC_Divisiones[Fecha] ) >= DATE ( 2022, 10, 1 ) && NOT ISBLANK ( Act ) && NOT ISBLANK ( Base ),
        DIVIDE ( Act, Base ) - 1
    )''', 'Variación acumulada desde la base del IPC (octubre 2022). Antes de ese mes queda en blanco.')
for lab, cod in [('General', '00'), ('Alimentos', '01')]:
    m(f'Var interanual {lab} %', 'Alimentos vs general', '0.00%', f'CALCULATE ( [Var interanual %], Divisiones[CodDivision] = "{cod}" )')
    m(f'Var mensual {lab} %', 'Alimentos vs general', '0.00%', f'CALCULATE ( [Var mensual %], Divisiones[CodDivision] = "{cod}" )')
    m(f'Acumulado año {lab} %', 'Alimentos vs general', '0.00%', f'CALCULATE ( [Acumulado año %], Divisiones[CodDivision] = "{cod}" )')
    m(f'Var desde oct-2022 {lab} %', 'Alimentos vs general', '0.00%', f'CALCULATE ( [Var desde oct-2022 %], Divisiones[CodDivision] = "{cod}" )')
m('Brecha alimentos vs general (pp)', 'Alimentos vs general', '+0.00;-0.00;0.00', '''
VAR A = [Var interanual Alimentos %]
VAR G = [Var interanual General %]
RETURN
    IF ( NOT ISBLANK ( A ) && NOT ISBLANK ( G ), ( A - G ) * 100 )''', 'Diferencia en puntos porcentuales entre la inflación interanual de alimentos y la general.')
m('Incidencia interanual (pp)', 'Incidencias', '0.00', '''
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
    )''', 'Puntos de la inflación interanual general que aporta cada división. Suma de divisiones = inflación general. Válida desde oct-2023 (necesita 12 meses dentro de la base 2022).')
m('Incidencia Alimentos (pp)', 'Incidencias', '0.00', 'CALCULATE ( [Incidencia interanual (pp)], Divisiones[CodDivision] = "01" )')
m('Peso de Alimentos en la inflación %', 'Incidencias', '0%', 'DIVIDE ( [Incidencia Alimentos (pp)], CALCULATE ( [Incidencia interanual (pp)], REMOVEFILTERS ( Divisiones ) ) )')
m('Var interanual división %', 'Incidencias', '0.00%', 'IF ( SELECTEDVALUE ( Divisiones[CodDivision] ) <> "00", [Var interanual %] )', 'Suba en 12 meses de cada división. El índice general queda en blanco para no mezclarlo en el ranking.')
m('Color barra división', 'Formato', '', '''
IF ( SELECTEDVALUE ( Divisiones[CodDivision] ) = "01", "#0F3828", "#E3D5BA" )''', 'Verde para Alimentos, beige para el resto.')
m('Índice ítem', 'Detalle alimentos', '0.00', '''
VAR UltFecha = MAX ( IPC_Detalle[Fecha] )
RETURN
    IF (
        HASONEVALUE ( ItemsIPC[CodItem] ),
        CALCULATE ( SUM ( IPC_Detalle[Indice] ), IPC_Detalle[Fecha] = UltFecha )
    )''')
m('Var interanual ítem %', 'Detalle alimentos', '0.00%', '''
VAR Act = [Índice ítem]
VAR Ant = CALCULATE ( [Índice ítem], DATEADD ( Calendario[Date], -12, MONTH ) )
RETURN
    IF ( NOT ISBLANK ( Act ) && NOT ISBLANK ( Ant ), DIVIDE ( Act, Ant ) - 1 )''')
m('Incidencia en alimentos (pp)', 'Detalle alimentos', '0.00', '''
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
    )''', 'Puntos de la inflación interanual de Alimentos y bebidas no alcohólicas que aporta cada ítem. Usar siempre con un solo nivel (ver medidas por clase y por producto).')
m('Incidencia clase (pp)', 'Detalle alimentos', '0.00', '''
CALCULATE (
    [Incidencia en alimentos (pp)],
    KEEPFILTERS ( ItemsIPC[Nivel] = "Clase" ),
    KEEPFILTERS ( ItemsIPC[EsAlimentos] = TRUE () )
)''', 'Incidencia de las 15 clases de la división Alimentos y bebidas no alcohólicas. Suman la inflación interanual de alimentos.')
m('Incidencia producto (pp)', 'Detalle alimentos', '0.00', '''
CALCULATE (
    [Incidencia en alimentos (pp)],
    KEEPFILTERS ( ItemsIPC[Nivel] = "Producto" ),
    KEEPFILTERS ( ItemsIPC[EsAlimentos] = TRUE () )
)''')
m('Var interanual producto %', 'Detalle alimentos', '0.00%', '''
VAR Prod =
    CALCULATETABLE (
        VALUES ( ItemsIPC[CodItem] ),
        KEEPFILTERS ( ItemsIPC[Nivel] = "Producto" ),
        KEEPFILTERS ( ItemsIPC[EsAlimentos] = TRUE () )
    )
RETURN
    IF ( COUNTROWS ( Prod ) = 1, CALCULATE ( [Var interanual ítem %], Prod ) )''')
m('Var interanual corte vacuno %', 'Detalle alimentos', '0.0%', '''
IF (
    SELECTEDVALUE ( ItemsIPC[CodItem] ) IN { "01122101", "01122102", "01122103", "01122104", "01122105", "01122106", "01122107", "01122108", "01122109", "01122110", "01122111", "01122112", "01122113" },
    [Var interanual producto %]
)''', 'Suba en 12 meses de cada corte de carne vacuna; en blanco para el resto de los productos.')
m('Var interanual pollo y cerdo %', 'Detalle alimentos', '0.0%', '''
IF (
    SELECTEDVALUE ( ItemsIPC[CodItem] ) IN { "01122201", "01122202", "01122401", "01122402", "01122403" },
    [Var interanual producto %]
)''', 'Suba en 12 meses de pollo y cerdo, para comparar con la carne vacuna.')
m('Incidencia carne en alimentos (pp)', 'Detalle alimentos', '0.00', 'CALCULATE ( [Incidencia en alimentos (pp)], ItemsIPC[CodItem] = "0112" )', 'Puntos de la inflación de alimentos que aporta la clase Carne y derivados.')
m('Parte de la carne en alimentos %', 'Detalle alimentos', '0%', 'DIVIDE ( [Incidencia carne en alimentos (pp)], CALCULATE ( [Var interanual %], Divisiones[CodDivision] = "01" ) * 100 )', 'Qué parte de la suba de alimentos explica la carne.')
m('Último dato (texto)', 'Textos', '', '''
VAR F = CALCULATE ( MAX ( IPC_Divisiones[Fecha] ), REMOVEFILTERS ( Calendario ) )
VAR NombreMes = SWITCH ( MONTH ( F ), 1, "enero", 2, "febrero", 3, "marzo", 4, "abril", 5, "mayo", 6, "junio", 7, "julio", 8, "agosto", 9, "setiembre", 10, "octubre", 11, "noviembre", 12, "diciembre" )
RETURN
    "IPC Uruguay, INE · último dato: " & NombreMes & " " & YEAR ( F )''')

mb = ''
for name, folder, fmt, dax, desc in M:
    if desc: mb += f'\t/// {desc}\n'
    lines = dax.split('\n')
    if len(lines) == 1:
        mb += f"\tmeasure '{name}' = {lines[0]}\n"
    else:
        mb += f"\tmeasure '{name}' =\n" + ''.join(f'\t\t\t{l}\n' for l in lines)
    if fmt: mb += f'\t\tformatString: {fmt}\n'
    mb += f'\t\tdisplayFolder: {folder}\n\t\tlineageTag: {g()}\n\n'
mb += col('Columna', 'int64', '[x]', calc=True, hidden=True)
mb += '\tpartition Medidas = calculated\n\t\tmode: import\n\t\tsource = ROW ( "x", 0 )\n\n'
w(f'{SM}/definition/tables/Medidas.tmdl', f"table Medidas\n\tlineageTag: {g()}\n\n" + mb)

rels = [('IPC_Divisiones', 'Fecha', 'Calendario', 'Date'), ('IPC_Detalle', 'Fecha', 'Calendario', 'Date'),
        ('IPC_Divisiones', 'CodDivision', 'Divisiones', 'CodDivision'), ('IPC_Detalle', 'CodItem', 'ItemsIPC', 'CodItem')]
w(f'{SM}/definition/relationships.tmdl', ''.join(f"relationship {g()}\n\tfromColumn: {a}.{b}\n\ttoColumn: {c}.{d}\n\n" for a, b, c, d in rels))

# ---------------- report ----------------
S = 'https://developer.microsoft.com/json-schemas/fabric/item/report'
wj(f'{RP}/definition.pbir', {"$schema": f"{S}/definitionProperties/1.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
wj(f'{RP}/.platform', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": "Report", "displayName": NAME}, "config": {"version": "2.0", "logicalId": g()}})
wj(f'{RP}/definition/version.json', {"$schema": f"{S}/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
theme = json.load(open(sys.argv[2]))
wj(f'{RP}/StaticResources/RegisteredResources/TemaInflacionUY.json', theme)
wj(f'{RP}/StaticResources/SharedResources/BaseThemes/CY24SU06.json', theme)
wj(f'{RP}/definition/report.json', {
    "$schema": f"{S}/definition/report/2.0.0/schema.json",
    "themeCollection": {"baseTheme": {"name": "CY24SU06", "reportVersionAtImport": "5.55", "type": "SharedResources"},
                        "customTheme": {"name": "TemaInflacionUY.json", "reportVersionAtImport": "5.55", "type": "RegisteredResources"}},
    "resourcePackages": [
        {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU06", "path": "BaseThemes/CY24SU06.json", "type": "BaseTheme"}]},
        {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "TemaInflacionUY.json", "path": "TemaInflacionUY.json", "type": "CustomTheme"}]}],
    "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})

def F_meas(p): return {"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": p}}
def F_col(t, p): return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": p}}
def proj(f):
    f, nombre = f if isinstance(f, tuple) else (f, None)   # (campo, nombre que se lee)
    k = 'Measure' if 'Measure' in f else 'Column'
    ent = f[k]['Expression']['SourceRef']['Entity']; p = f[k]['Property']
    r = {"field": f, "queryRef": f"{ent}.{p}", "nativeQueryRef": p}
    return dict(r, displayName=nombre) if nombre else r
def lv(v): return {"expr": {"Literal": {"Value": v}}}
def lit(s): return {"expr": {"Literal": {"Value": "'" + s.replace("'", "''") + "'"}}}
def vis(page, key, vtype, x, y, wd, ht, roles=None, title=None, sort=None, objects=None, z=0):
    name = hx(page + key)
    v = {"visualType": vtype}
    if roles:
        v["query"] = {"queryState": {r: {"projections": [proj(f) for f in fs]} for r, fs in roles.items()}}
        if sort: v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": True}
    if objects: v["objects"] = objects
    if title:
        v["visualContainerObjects"] = {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": lit(title)}}]}
    if vtype != 'textbox': v["drillFilterOtherVisuals"] = True
    obj = {"$schema": f"{S}/definition/visualContainer/2.0.0/schema.json", "name": name,
           "position": {"x": x, "y": y, "z": z, "width": wd, "height": ht, "tabOrder": z}, "visual": v}
    wj(f'{RP}/definition/pages/{hx(page)}/visuals/{name}/visual.json', obj)
def textbox(page, key, x, y, wd, ht, runs):
    paras = [{"textRuns": [{"value": t, "textStyle": st} for t, st in para]} for para in runs]
    vis(page, key, 'textbox', x, y, wd, ht, objects={"general": [{"properties": {"paragraphs": paras}}]})
B = {"fontWeight": "bold", "fontSize": "20pt", "color": "#252423"}
SUB = {"fontSize": "11pt", "color": "#605E5C"}
TXTS = {"fontSize": "12pt", "color": "#252423"}
pages = [('p1', '1 · Alimentos y general'), ('p2', '2 · Qué empuja'), ('p3', '3 · Adentro de alimentos'), ('p4', '4 · La carne')]
for pid, disp in pages:
    wj(f'{RP}/definition/pages/{hx(pid)}/page.json', {"$schema": f"{S}/definition/page/2.0.0/schema.json", "name": hx(pid), "displayName": disp, "displayOption": "FitToPage", "height": 720, "width": 1280})
wj(f'{RP}/definition/pages/pages.json', {"$schema": f"{S}/definition/pagesMetadata/1.0.0/schema.json", "pageOrder": [hx(p) for p, _ in pages], "activePageName": hx('p1')})

INS1 = ('Los alimentos no suben más que el resto: pesan más. En noviembre de 2026 la inflación de alimentos (4,97%) quedó al nivel de la general (5,04%), '
        'después de estar por encima casi todo el período: lo hizo en 117 de los 180 meses desde diciembre de 2011.')
# Page 1
textbox('p1', 'titulo', 24, 12, 900, 64, [[('Los alimentos no suben más: pesan más', B)]])
vis('p1', 'sub', 'card', 930, 16, 326, 56, roles={"Values": [F_meas('Último dato (texto)')]},
    objects={"labels": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "10D"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#605E5C'"}}}}}}}], "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]})
cards = [('k1', 'Var interanual General %', 'Inflación general (12 meses)'), ('k2', 'Var interanual Alimentos %', 'Inflación de alimentos (12 meses)'),
         ('k3', 'Brecha alimentos vs general (pp)', 'Brecha alimentos - general (pp)'), ('k4', 'Acumulado año Alimentos %', 'Alimentos en lo que va del año')]
for i, (k, meas, t) in enumerate(cards):
    vis('p1', k, 'card', 24 + i * 310, 88, 294, 120, roles={"Values": [F_meas(meas)]}, title=t, z=i + 1)
vis('p1', 'linea', 'lineChart', 24, 224, 820, 480, roles={"Category": [(F_col('Calendario', 'InicioMes'), 'Mes')], "Y": [F_meas('Var interanual Alimentos %'), F_meas('Var interanual General %')]},
    title='Inflación interanual: alimentos vs general (2011-2026)', z=10)
vis('p1', 'brecha', 'clusteredColumnChart', 860, 224, 396, 268, roles={"Category": [F_col('Calendario', 'Año')], "Y": [F_meas('Brecha alimentos vs general (pp)')]},
    title='Brecha a fin de cada año (pp)', z=11)
textbox('p1', 'insight', 860, 504, 396, 200, [[('Lo que muestran los datos', {"fontWeight": "bold", "fontSize": "12pt", "color": "#252423"})], [(INS1, TXTS)]])
# Page 2
textbox('p2', 'titulo', 24, 12, 1232, 64, [[('Lo que más empuja no es lo que más sube', B)]])
bar_color = {"dataPoint": [{"properties": {"fill": {"solid": {"color": {"expr": F_meas('Color barra división')}}}}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]}
vis('p2', 'incid', 'clusteredBarChart', 24, 88, 640, 616, roles={"Category": [(F_col('Divisiones', 'DivisionCorta'), 'División')], "Y": [F_meas('Incidencia interanual (pp)')]},
    title='Puntos de la inflación interanual que aporta cada división', sort=(F_meas('Incidencia interanual (pp)'), 'Descending'), objects=bar_color, z=1)
vis('p2', 'vardiv', 'clusteredBarChart', 680, 88, 576, 400, roles={"Category": [(F_col('Divisiones', 'DivisionCorta'), 'División')], "Y": [F_meas('Var interanual división %')]},
    title='Inflación interanual de cada división', sort=(F_meas('Var interanual división %'), 'Descending'), objects=bar_color, z=2)
vis('p2', 'kinc', 'card', 680, 504, 280, 108, roles={"Values": [F_meas('Incidencia Alimentos (pp)')]}, title='Puntos que aporta Alimentos', z=3)
vis('p2', 'kpeso', 'card', 976, 504, 280, 108, roles={"Values": [F_meas('Peso de Alimentos en la inflación %')]}, title='Parte que explica Alimentos', z=4)
textbox('p2', 'insight', 680, 616, 576, 90, [[('Alimentos aporta 1,32 de los 5,04 puntos: es la división que más empuja, aunque su suba no sea la más alta. Transporte (7,7%) y Restaurantes (7,5%) suben más, pero pesan menos en la canasta.', dict(TXTS, fontSize='11pt'))]])
# Page 3
textbox('p3', 'titulo', 24, 12, 1232, 64, [[('Adentro de alimentos, manda la carne', B)]])
vis('p3', 'clases', 'clusteredBarChart', 24, 88, 600, 400, roles={"Category": [(F_col('ItemsIPC', 'Nombre'), 'Clase')], "Y": [F_meas('Incidencia clase (pp)')]},
    title='Puntos de la inflación de alimentos que aporta cada clase', sort=(F_meas('Incidencia clase (pp)'), 'Descending'), z=1,
    objects={"labels": [{"properties": {"show": lv('true')}}], "valueAxis": [{"properties": {"show": lv('false')}}],   # las 15 clases sin barra vertical: el valor va en la etiqueta
             "categoryAxis": [{"properties": {"showAxisTitle": lv('false'), "fontSize": lv('9D'), "preferredCategoryWidth": lv('20D'), "innerPadding": lv('20L')}}]})
vis('p3', 'tabla', 'tableEx', 640, 88, 616, 616, roles={"Values": [(F_col('ItemsIPC', 'Nombre'), 'Producto'), (F_meas('Var interanual producto %'), 'Suba en 12 meses'), (F_meas('Incidencia producto (pp)'), 'Aporte (pp)')]},
    title='Productos: suba en 12 meses y aporte (pp)', sort=(F_meas('Incidencia producto (pp)'), 'Descending'), z=2)
vis('p3', 'acum', 'lineChart', 24, 504, 600, 200, roles={"Category": [(F_col('Calendario', 'InicioMes'), 'Mes')], "Y": [F_meas('Var desde oct-2022 Alimentos %'), F_meas('Var desde oct-2022 General %')]},
    title='Suba acumulada desde octubre 2022', z=3)
# Page 4: la carne (lleva la historia al capítulo siguiente)
# Los dos gráficos van de 0 a 35% para que las barras se puedan comparar entre sí; si un corte pasa de 35%, subir el tope
misma_escala = {"labels": [{"properties": {"show": lv('true')}}], "valueAxis": [{"properties": {"start": lv('0D'), "end": lv('0.35D')}}]}
textbox('p4', 'titulo', 24, 12, 900, 64, [[('Todos los cortes vacunos subieron más de 11%', B)]])
vis('p4', 'sub', 'card', 930, 16, 326, 56, roles={"Values": [F_meas('Último dato (texto)')]},
    objects={"labels": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "10D"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#605E5C'"}}}}}}}], "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]})
vis('p4', 'kcarne', 'card', 24, 88, 608, 120, roles={"Values": [F_meas('Incidencia carne en alimentos (pp)')]}, title='Puntos de la suba de alimentos que aporta la carne', z=1)
vis('p4', 'kparte', 'card', 648, 88, 608, 120, roles={"Values": [F_meas('Parte de la carne en alimentos %')]}, title='Parte de la suba de alimentos que explica la carne', z=2)
vis('p4', 'cortes', 'clusteredBarChart', 24, 224, 620, 480, roles={"Category": [(F_col('ItemsIPC', 'Nombre'), 'Corte')], "Y": [F_meas('Var interanual corte vacuno %')]},
    title='Carne vacuna: suba de cada corte en 12 meses', sort=(F_meas('Var interanual corte vacuno %'), 'Descending'), z=3, objects=misma_escala)
vis('p4', 'otras', 'clusteredBarChart', 660, 224, 596, 300, roles={"Category": [(F_col('ItemsIPC', 'Nombre'), 'Producto')], "Y": [F_meas('Var interanual pollo y cerdo %')]},
    title='Pollo y cerdo: suba en 12 meses', sort=(F_meas('Var interanual pollo y cerdo %'), 'Descending'), z=4,
    objects=dict(misma_escala, dataPoint=[{"properties": {"fill": {"solid": {"color": lv("'#C7AB6E'")}}}}]))
textbox('p4', 'insight', 660, 540, 596, 164, [[('Lo que muestran los datos', {"fontWeight": "bold", "fontSize": "12pt", "color": "#252423"})], [('La carne aporta 2,84 de los 4,97 puntos de la suba de alimentos. Todos los cortes vacunos subieron entre 11,7% y 29,6%, mientras el pollo entero subió 1,4%. La pregunta que sigue: ¿tiene que ver con el récord de precio de exportación? Está en el tablero del-puerto-al-super.', TXTS)]])
print('ok', len(M), 'measures')
wj(f'{OUT}/{NAME}.pbip', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
w(f'{OUT}/.gitignore', '**/.pbi/localSettings.json\n**/.pbi/cache.abf\n')
