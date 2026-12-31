"""Aplica la identidad visual de Juan Pablo Beritán a un proyecto PBIP de Power BI.

Qué hace:
1. Reemplaza el tema por TemaJPBeritan.json (verde y dorado, Roboto).
2. Genera un fondo por página (franja superior verde, firma, acentos dorados sobre las tarjetas
   pie con la fuente y, si hay tema/clave-colores.json, la línea que explica los colores)
   y lo registra como imagen de fondo de la página.
3. Ajusta el título y el subtítulo de cada página para que se lean sobre la franja verde.

Uso:  python aplicar_marca.py <carpeta .Report> <carpeta con Roboto*.ttf> "<texto del pie>" [tema/]
Necesita Pillow. Se puede correr varias veces: siempre parte de lo que generó build_pbip.py
(si se vuelve a correr build_pbip.py, hay que volver a correr este script).
"""
import json, glob, os, sys
from PIL import Image, ImageDraw, ImageFont

REPORT, FONTS, PIE = sys.argv[1], sys.argv[2], sys.argv[3]
TEMA_DIR = sys.argv[4] if len(sys.argv) > 4 else None
# Monograma JB dorado (tema/logo-jb-dorado.png); si no está, el fondo va sin logo
LOGO = os.path.join(TEMA_DIR, 'logo-jb-dorado.png') if TEMA_DIR else None
# Qué marca cada color, por página (tema/clave-colores.json); se dibuja abajo a la izquierda
CLAVE_F = os.path.join(TEMA_DIR, 'clave-colores.json') if TEMA_DIR else None
CLAVE = json.load(open(CLAVE_F, encoding='utf-8')) if CLAVE_F and os.path.exists(CLAVE_F) else {}
LOGO_X, LOGO_H, TXT_X = 22, 54, 66   # el título arranca a la derecha del logo
S = 2                      # el fondo se dibuja al doble para que se vea nítido
W, H, BAND = 1280, 720, 80

# Paleta de marca (mismos verde y dorado del banner de LinkedIn)
PAGE = (255, 250, 244); DARK_A = (4, 35, 21); DARK_B = (15, 56, 40)
GOLD_T = (227, 213, 186); GOLD_B = (199, 171, 110); GOLD = (199, 171, 110)
OFF = (227, 213, 186); MUTED = '#4F5E55'

# Roboto se ve solo donde está instalada. La lista de respaldo evita que Power BI caiga en una letra con serifa.
ROBOTO = "Roboto, 'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif"
ROBOTO_M = "'Roboto Medium', Roboto, 'Segoe UI Semibold', wf_segoe-ui_semibold, 'Segoe UI', helvetica, arial, sans-serif"

TEMA = {
  "name": "TemaJPBeritan",
  "dataColors": ["#0F3828", "#C7AB6E", "#757566", "#E3D5BA", "#8C7440", "#1D5A41", "#A63A2B", "#042315"],
  "foreground": "#042315", "foregroundNeutralSecondary": "#4F5E55", "foregroundNeutralTertiary": "#757566",
  "background": "#FFFFFF", "backgroundLight": "#FFFAF4", "backgroundNeutral": "#E3D5BA",
  "tableAccent": "#0F3828", "hyperlink": "#0F3828",
  "good": "#1B6B45", "neutral": "#C7AB6E", "bad": "#A63A2B",
  "maximum": "#0F3828", "center": "#C7AB6E", "minimum": "#F1E9DA", "null": "#E3D5BA",
  "textClasses": {
    "callout": {"fontFace": ROBOTO, "fontSize": 30, "color": "#042315"},
    "title": {"fontFace": ROBOTO_M, "fontSize": 12, "color": "#042315"},
    "header": {"fontFace": ROBOTO_M, "fontSize": 11, "color": "#042315"},
    "label": {"fontFace": ROBOTO, "fontSize": 10, "color": "#4F5E55"}
  },
  "visualStyles": {
    "page": {"*": {
      "background": [{"color": {"solid": {"color": "#FFFAF4"}}, "transparency": 0}],
      "outspace": [{"color": {"solid": {"color": "#FFFAF4"}}, "transparency": 0}]
    }},
    "*": {"*": {
      "background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
      "border": [{"show": True, "color": {"solid": {"color": "#E3D5BA"}}, "radius": 6, "width": 1}],
      "dropShadow": [{"show": False}],
      "title": [{"show": True, "fontFamily": ROBOTO_M, "fontSize": 11, "fontColor": {"solid": {"color": "#4F5E55"}}}],
      "padding": [{"top": 10, "bottom": 10, "left": 14, "right": 14}],
      "categoryAxis": [{"labelColor": {"solid": {"color": "#4F5E55"}}, "fontFamily": ROBOTO, "gridlineShow": False}],
      "valueAxis": [{"showAxisTitle": False, "labelColor": {"solid": {"color": "#4F5E55"}}, "fontFamily": ROBOTO,
                     "gridlineColor": {"solid": {"color": "#EADFCB"}}, "gridlineStyle": "solid"}],
      "legend": [{"labelColor": {"solid": {"color": "#4F5E55"}}, "fontFamily": ROBOTO, "position": "TopLeft"}]
    }},
    "card": {"*": {
      "labels": [{"color": {"solid": {"color": "#042315"}}, "fontFamily": ROBOTO, "fontSize": 28}],
      "categoryLabels": [{"color": {"solid": {"color": "#4F5E55"}}, "fontFamily": ROBOTO, "fontSize": 10}]
    }},
    "tableEx": {"*": {
      "grid": [{"gridHorizontalColor": {"solid": {"color": "#EADFCB"}}, "rowPadding": 4}],
      "columnHeaders": [{"fontColor": {"solid": {"color": "#4F5E55"}}, "backColor": {"solid": {"color": "#FFFFFF"}}, "fontFamily": ROBOTO_M}],
      "values": [{"fontFamily": ROBOTO, "fontColorPrimary": {"solid": {"color": "#042315"}},
                  "backColorSecondary": {"solid": {"color": "#FFFFFF"}}}]
    }},
    "pivotTable": {"*": {
      "columnHeaders": [{"fontColor": {"solid": {"color": "#4F5E55"}}, "backColor": {"solid": {"color": "#FFFFFF"}}, "fontFamily": ROBOTO_M}],
      "rowHeaders": [{"fontFamily": ROBOTO, "fontColor": {"solid": {"color": "#042315"}}}],
      "values": [{"fontFamily": ROBOTO, "backColorPrimary": {"solid": {"color": "#FFFFFF"}}, "backColorSecondary": {"solid": {"color": "#FFFFFF"}}}]
    }},
    "slicer": {"*": {
      "items": [{"fontFamily": ROBOTO, "fontColor": {"solid": {"color": "#042315"}}}],
      "header": [{"fontFamily": ROBOTO_M, "fontColor": {"solid": {"color": "#042315"}}}]
    }},
    "textbox": {"*": {"background": [{"show": False}], "border": [{"show": False}], "dropShadow": [{"show": False}]}}
  }
}

def fnt(name, size): return ImageFont.truetype(os.path.join(FONTS, name), int(size * S))
F_REG, F_MED, F_IT = 'Roboto-Regular.ttf', 'Roboto-Medium.ttf', 'Roboto-Italic.ttf'

def gold_text(img, x, y, text, font, sp=0):
    d = ImageDraw.Draw(img); tw = sum(d.textlength(c, font=font) + sp * S for c in text) - sp * S
    asc, desc = font.getmetrics()
    m = Image.new('L', (int(tw) + 8, asc + desc + 4), 0); md = ImageDraw.Draw(m); cx = 0
    for c in text: md.text((cx, 0), c, font=font, fill=255); cx += md.textlength(c, font=font) + sp * S
    g = Image.new('RGB', m.size); gd = ImageDraw.Draw(g)
    for yy in range(m.size[1]):
        t = yy / max(1, m.size[1] - 1)
        gd.line((0, yy, m.size[0], yy), fill=tuple(int(GOLD_T[i] * (1 - t) + GOLD_B[i] * t) for i in range(3)))
    img.paste(g, (int(x), int(y)), m)
    return tw

def clave(img, items):
    """Línea chica abajo a la izquierda que explica qué marca cada color de la página."""
    if not items: return
    d = ImageDraw.Draw(img, 'RGBA'); f = fnt(F_REG, 8.5); fm = fnt(F_MED, 8.5); x = 24 * S; y = 707 * S
    d.text((x, y), 'Colores:', font=fm, fill=(79, 94, 85, 255)); x += d.textlength('Colores:', font=fm) + 8 * S
    asc = f.getmetrics()[0]
    for color, txt in items:
        c = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
        top = y + asc - 8 * S
        d.rounded_rectangle((x, top, x + 8 * S, top + 8 * S), radius=2 * S, fill=c + (255,)); x += 12 * S
        d.text((x, y), txt, font=f, fill=(79, 94, 85, 255)); x += d.textlength(txt, font=f) + 14 * S

def fondo(cards, items=None):
    img = Image.new('RGB', (W * S, H * S), PAGE); d = ImageDraw.Draw(img, 'RGBA')
    band = Image.linear_gradient('L').rotate(90, expand=True).resize((W * S, BAND * S))
    img.paste(Image.composite(Image.new('RGB', band.size, DARK_A), Image.new('RGB', band.size, DARK_B), band), (0, 0))
    d.rectangle((0, BAND * S - S, W * S, BAND * S), fill=GOLD + (200,))
    if LOGO and os.path.exists(LOGO):
        lg = Image.open(LOGO).convert('RGBA'); lw = round(lg.width * LOGO_H * S / lg.height)
        lg = lg.resize((lw, LOGO_H * S), Image.LANCZOS)
        img.paste(lg, (LOGO_X * S, (BAND - LOGO_H) // 2 * S), lg)
    tx = (TXT_X + 2) if LOGO and os.path.exists(LOGO) else 26
    tw = gold_text(img, tx * S, 56 * S, 'JUAN PABLO BERITÁN', fnt(F_MED, 9.5), 3)
    d.text((tx * S + tw + 10 * S, 56 * S), '·  ANALISTA DE DATOS', font=fnt(F_REG, 9.5), fill=OFF + (200,))
    for (x, y, w, h) in cards:   # acento dorado sobre cada tarjeta de indicador
        d.rounded_rectangle((x * S, (y - 4) * S, (x + w) * S, (y + 2) * S), radius=3 * S, fill=GOLD + (255,))
    f = fnt(F_REG, 8.5); tw = d.textlength(PIE, font=f)
    d.text(((W - 24) * S - tw, 707 * S), PIE, font=f, fill=(79, 94, 85, 255))
    clave(img, items)
    return img

defn = os.path.join(REPORT, 'definition'); reg = os.path.join(REPORT, 'StaticResources', 'RegisteredResources')
report = json.load(open(os.path.join(defn, 'report.json')))
# 1) tema
for old in glob.glob(os.path.join(reg, '*.json')): os.remove(old)
json.dump(TEMA, open(os.path.join(reg, 'TemaJPBeritan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
if TEMA_DIR:
    json.dump(TEMA, open(os.path.join(TEMA_DIR, 'TemaJPBeritan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
report['themeCollection']['customTheme']['name'] = 'TemaJPBeritan.json'
items = [{"name": "TemaJPBeritan.json", "path": "TemaJPBeritan.json", "type": "CustomTheme"}]

LIGHT_TITLE = '#FFFAF4'
val = lambda s: {"expr": {"Literal": {"Value": s}}}
margen = lambda arriba, abajo, lados: [{"properties": {"top": val(f"{arriba}D"), "bottom": val(f"{abajo}D"), "left": val(f"{lados}D"), "right": val(f"{lados}D")}}]
for pj in sorted(glob.glob(os.path.join(defn, 'pages', '*', 'page.json'))):
    page = json.load(open(pj)); pdir = os.path.dirname(pj); cards = []
    # tarjetas chicas de variación de esta página: la tarjeta que las contiene les deja lugar abajo
    todas = [json.load(open(x)) for x in glob.glob(os.path.join(pdir, 'visuals', '*', 'visual.json'))]
    chicas = [x['position'] for x in todas if x['visual']['visualType'] == 'card' and x['position']['height'] < 50]
    for vj in glob.glob(os.path.join(pdir, 'visuals', '*', 'visual.json')):
        v = json.load(open(vj)); pos = v['position']; vis = v['visual']; t = vis['visualType']
        if t == 'card' and pos['y'] < BAND:        # subtítulo sobre la franja: texto claro, sin caja
            vis.setdefault('objects', {})['labels'] = [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "10D"}}},
                "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#E3D5BA'"}}}}}}}]
            vis['visualContainerObjects'] = {k: [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]
                                             for k in ('background', 'border', 'dropShadow', 'title')}
            vis['objects']['categoryLabels'] = [{"properties": {"show": val("false")}}]
            vis['visualContainerObjects']['padding'] = margen(0, 0, 0)
        elif t == 'card' and pos['height'] < 50:  # línea de variación: ya viene sin caja desde build_pbip.py
            vis['visualContainerObjects']['padding'] = margen(0, 0, 0)
        elif t == 'card':
            cards.append((pos['x'], pos['y'], pos['width'], pos['height']))
            # el título ya dice qué es: sin el nombre de la medida, que además tapaba la línea de variación
            vis.setdefault('objects', {})['categoryLabels'] = [{"properties": {"show": val("false")}}]
            if any(pos['x'] <= c['x'] < pos['x'] + pos['width'] and pos['y'] <= c['y'] < pos['y'] + pos['height'] for c in chicas):
                vis.setdefault('visualContainerObjects', {})['padding'] = margen(10, 34, 14)
        elif t == 'slicer':                       # filtro: un solo rótulo (el encabezado) y lugar para la lista
            tit = vis.get('visualContainerObjects', {}).get('title', [{}])[0].get('properties', {}).get('text')
            if tit:
                vis.setdefault('objects', {})['header'] = [{"properties": {"show": val("true"), "text": tit, "textSize": val("10D")}}]
                vis['visualContainerObjects']['title'] = [{"properties": {"show": val("false")}}]
                vis['visualContainerObjects']['padding'] = margen(4, 4, 10)
        elif t == 'textbox':
            if pos['y'] < BAND and pos['x'] == 24 and LOGO and os.path.exists(LOGO):
                pos['x'] = TXT_X; pos['width'] -= TXT_X - 24      # deja lugar al logo
            if pos['y'] < BAND:                   # el título entra en un renglón también con la letra de respaldo, sin tocar la línea de la firma
                pos['y'] = 8
                vis.setdefault('visualContainerObjects', {})['padding'] = [{"properties": dict(margen(0, 10, 14)[0]['properties'], right=val('0D'))}]
            for para in vis['objects']['general'][0]['properties']['paragraphs']:
                for run in para['textRuns']:
                    st = run.setdefault('textStyle', {}); st['fontFamily'] = ROBOTO
                    if pos['y'] < BAND: st['color'] = LIGHT_TITLE; st['fontWeight'] = 'normal'; st['fontSize'] = '22pt'
                    elif st.get('fontWeight') == 'bold': st['color'] = '#0F3828'
                    else: st['color'] = '#042315'
        json.dump(v, open(vj, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    name = f"fondo-{page['name']}.png"
    fondo(cards, CLAVE.get(page.get('displayName'))).save(os.path.join(reg, name), optimize=True)
    items.append({"name": name, "path": name, "type": "Image"})
    lit = lambda s: {"expr": {"Literal": {"Value": s}}}
    page['objects'] = {"background": [{"properties": {
        "image": {"image": {"name": lit(f"'{name}'"),
                            "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": name}}},
                            "scaling": lit("'Fit'")}},
        "transparency": lit("0D")}}]}
    json.dump(page, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
for pkg in report['resourcePackages']:
    if pkg['name'] == 'RegisteredResources': pkg['items'] = items
json.dump(report, open(os.path.join(defn, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('marca aplicada:', REPORT, len(items) - 1, 'páginas')
