import pandas as pd
import database as db
import config as cfg

file_path = r'encendido_sitios_unired\formato_seguimiento_despliegue.xlsx'
df_mocn = pd.read_excel(file_path, sheet_name='MOCN')
columnas = [
    'ID Unired', 'ID TEM', 'Nombre Sitio', 'Despliegue',
    'Zona', 'Departamento', 'Ciudad', 'Latitud', 'Longitud', 'Fecha encendido'
]
df_mocn_filtrado = df_mocn[columnas].copy()
df_mocn_filtrado.rename(columns={
    'ID Unired': 'id_unired',
    'ID TEM': 'id_tem',
    'Nombre Sitio': 'site_name',
    'Despliegue': 'deployment',
    'Zona': 'zona',
    'Departamento': 'departamento',
    'Ciudad': 'ciudad',
    'Latitud': 'latitud',
    'Longitud': 'longitud',
    'Fecha encendido': 'fecha_encendido'
}, inplace=True)
db.save_encendido_to_sql(df_mocn_filtrado)
print("Saved Deployment.")

unired = db.get_mapper_info('OG')
encendido = db.get_encendido()

merged = unired.merge(encendido, left_on='codigo_unired', right_on='id_unired', how='inner', suffixes=('', '_encendido'))
merged['mes'] = merged['fecha_encendido']

cols = list(unired.columns)
if 'site_name' in merged.columns:
    cols.append('site_name')
matching_rows = merged[cols]

db.save_new_unired_to_sql(matching_rows, "union")
print("Saved Union.")

merged_left = unired.merge(encendido, left_on='codigo_unired', right_on='id_unired', how='left', suffixes=('', '_encendido'))
not_in_encendido = merged_left[merged_left['id_unired'].isna()]
cols = list(unired.columns)
if 'site_name' in merged_left.columns:
    cols.append('site_name')
not_in_encendido = not_in_encendido[cols]
not_in_encendido['site_name'] = not_in_encendido['departamento'].fillna('') + ', ' + not_in_encendido['municipio'].fillna('')
print(not_in_encendido)

db.save_new_unired_to_sql(not_in_encendido, "exclusion")
print("Saved Exclusion.")