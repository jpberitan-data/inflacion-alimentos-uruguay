import sys, openpyxl, pandas as pd, numpy as np, datetime as dt
R, OUT = sys.argv[1], sys.argv[2]
# --- Division series 2010+
wb=openpyxl.load_workbook(R+'/IPC_Division_Pais_desde_2010_base2022.xlsx',data_only=True,read_only=True)
ws=wb.worksheets[0]
rows=[]; names={}
for r in ws.iter_rows(min_row=2,values_only=True):
    a,m,d,v=r[:4]
    if isinstance(a,(int,float)) and isinstance(v,(int,float)):
        rows.append((dt.date(int(a),int(m),1),str(d).strip().zfill(2),float(v)))
    elif a is not None and str(a).strip().isdigit() and len(str(a).strip())==2 and m:
        names[str(a).strip()]=str(m).strip()
div=pd.DataFrame(rows,columns=['Fecha','CodDivision','Indice'])
# --- General index 1937+
wb=openpyxl.load_workbook(R+'/IPC_gral_y_variaciones_base2022.xlsx',data_only=True,read_only=True)
g=[]
for r in wb.worksheets[0].iter_rows(values_only=True):
    if isinstance(r[0],dt.datetime) and isinstance(r[1],(int,float)):
        g.append((r[0].date(),float(r[1]),r[2],r[4]))
gen=pd.DataFrame(g,columns=['Fecha','Indice','VarMensualINE','VarInteranualINE'])
# --- Detail since Oct 2022
wb=openpyxl.load_workbook(R+'/SERIE_PAIS_DivGrClScPr_desde_oct2022.xlsx',data_only=True,read_only=True)
ws=wb.worksheets[0]; it=ws.iter_rows(values_only=True)
hdr=None; det=[]
for r in it:
    if r[0]=='División': hdr=r; continue
    if hdr is None: continue
    desc=r[5]
    if desc is None or not any(isinstance(x,(int,float)) for x in r[7:]): continue
    codes=[(str(c).strip() if c is not None else '') for c in r[:5]]
    det.append((codes,str(desc).strip(),r[6],r[7:]))
dates=[h.date() for h in hdr[7:] if isinstance(h,dt.datetime)]
items=[]; facts=[]
lvl_names=['División','Grupo','Clase','Subclase','Producto']
for codes,desc,w,vals in det:
    nonempty=[c for c in codes if c]
    if desc=='GENERAL': cod='00'; lvl='General'; nivel=0
    else: cod=nonempty[-1]; nivel=len(nonempty); lvl=lvl_names[nivel-1]
    items.append(dict(CodItem=cod,Nivel=lvl,NivelNum=nivel,Descripcion=' '.join(desc.split()),
        Ponderacion=(float(w) if isinstance(w,(int,float)) else 1.0),
        CodDivision=codes[0] or '00',CodGrupo=codes[1],CodClase=codes[2],CodSubclase=codes[3],CodProducto=codes[4]))
    for d,v in zip(dates,vals):
        if isinstance(v,(int,float)): facts.append((d,cod,float(v)))
items=pd.DataFrame(items); fdet=pd.DataFrame(facts,columns=['Fecha','CodItem','Indice'])
dup=items.CodItem.duplicated().sum()
print('dates',dates[0],dates[-1],len(dates),'items',len(items),'dups',dup, items.Nivel.value_counts().to_dict())
print('division names',names)
# checks
w=items[items.Nivel=='División'].set_index('CodItem').Ponderacion
print('sum div weights',w.sum())
piv=fdet[fdet.CodItem.isin(w.index)].pivot(index='Fecha',columns='CodItem',values='Indice')
recon=(piv*w).sum(axis=1)/w.sum()
genD=fdet[fdet.CodItem=='00'].set_index('Fecha').Indice
print('max abs recon diff (Laspeyres check)',(recon-genD).abs().max())
# compare division series vs detail
m=div.merge(fdet,left_on=['Fecha','CodDivision'],right_on=['Fecha','CodItem'])
print('div vs detail max diff',(m.Indice_x-m.Indice_y).abs().max(), len(m))
mg=gen.merge(genD.reset_index(),on='Fecha'); print('gral vs detail max diff',(mg.Indice_x-mg.Indice_y).abs().max())
# write
import os; os.makedirs(OUT,exist_ok=True)
gen_long=gen[gen.Fecha>=dt.date(2010,12,1)][['Fecha','Indice']].assign(CodDivision='00')
# Corrección documentada: Transporte feb-2026 difiere entre archivos INE; se usa el valor del archivo detallado (consistente con el índice general)
fix=fdet[(fdet.CodItem=='07')&(fdet.Fecha==dt.date(2026,2,1))].Indice.iloc[0]
mask=(div.CodDivision=='07')&(div.Fecha==dt.date(2026,2,1)); print('fix 07 feb-26',div.loc[mask,'Indice'].values,'->',fix); div.loc[mask,'Indice']=fix
hist=pd.concat([gen_long,div])[['Fecha','CodDivision','Indice']].sort_values(['CodDivision','Fecha'])
hist.to_csv(OUT+'/ipc_divisiones_2010.csv',index=False,float_format='%.6f')
names={r.CodItem:r.Descripcion for r in items[items.Nivel=='División'].itertuples()}
dd=pd.DataFrame([('00','ÍNDICE GENERAL')]+sorted(names.items()),columns=['CodDivision','Division'])
# short names
short={'00':'Índice general','01':'Alimentos y bebidas no alcohólicas','02':'Bebidas alcohólicas y tabaco','03':'Ropa y calzado','04':'Vivienda y servicios','05':'Muebles y hogar','06':'Salud','07':'Transporte','08':'Información y comunicación','09':'Recreación y cultura','10':'Educación','11':'Restaurantes y alojamiento','12':'Seguros y finanzas','13':'Cuidado personal y otros'}
dd['DivisionCorta']=dd.CodDivision.map(short)
dd['Ponderacion']=dd.CodDivision.map(lambda c: 1.0 if c=='00' else w.get(c))
dd['Orden']=dd.CodDivision.astype(int)
dd['EsAlimentos']=dd.CodDivision.eq('01')
dd.to_csv(OUT+'/dim_division.csv',index=False)
fdet.sort_values(['CodItem','Fecha']).to_csv(OUT+'/ipc_detalle_2022.csv',index=False,float_format='%.6f')
corto={'0111':'Cereales','0112':'Carne y derivados','0113':'Pescados y mariscos','0114':'Lácteos y huevos','0115':'Aceites y grasas','0116':'Frutas','0117':'Hortalizas y legumbres','0118':'Azúcar y postres','0119':'Alimentos preparados','0121':'Jugos','0122':'Café','0123':'Té y yerba','0125':'Agua','0126':'Refrescos','0129':'Otras bebidas sin alcohol','011':'Alimentos','012':'Bebidas no alcohólicas'}
items['Nombre']=[corto.get(c, short.get(c) if n=='División' else d) for c,n,d in zip(items.CodItem,items.Nivel,items.Descripcion)]
items.loc[items.CodItem=='00','Nombre']='Índice general'
items['EsAlimentos']=items.CodDivision.eq('01')
items.to_csv(OUT+'/dim_item_ipc.csv',index=False)
print(dd)
