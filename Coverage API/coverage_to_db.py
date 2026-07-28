import datetime
import os
from zipfile import ZipFile
import json
from bs4 import BeautifulSoup
from sqlalchemy import create_engine, text

import config as cfg    # importamos las variables de config
# importamos la función para desencriptar las credenciales
from decrypt import decrypt

# Create a database connection using SQLAlchemy
engine = create_engine(
    f"""postgresql://{decrypt(cfg.DB_USER)}:{decrypt(cfg.DB_PASS)}@{cfg.HOST}:{cfg.PORT}/{cfg.DATABASE}""")


def unzip_coverage(in_path, out_path, tech):
    georef = {}
    files = os.listdir(in_path + tech + '/')
    for file in files:
        # print(file)
        kmz = ZipFile(in_path + tech + '/' + file, 'r')
        print(f"Unzip {out_path + tech + '/' + file[:-4]}")
        kmz.extractall(out_path + tech + '/' + file[:-4])
        georef_img = {}
        try:
            predictions = kmz.open('files/predictions.kml', 'r').read()
        except KeyError:
            predictions = kmz.open('doc.kml', 'r').read()
        # Parse kml predictions file
        cov_info = BeautifulSoup(predictions, 'xml')
        ground_overlays = cov_info.find_all('GroundOverlay')
        for gol in ground_overlays:
            # Get PNG image path
            img_path = gol.find('href').text
            # Get coordinates georeferenced png
            coords = {'north': float(gol.find('north').text),
                      'south': float(gol.find('south').text),
                      'east': float(gol.find('east').text),
                      'west': float(gol.find('west').text)}
            georef_img[img_path] = coords
        georef[file[:-4]] = georef_img
    return georef


# Extracting all the files of the zip into a specific location.
georef_lte = unzip_coverage(cfg.COV_PATH, cfg.OUT_PATH, 'LTE')
georef_umts = unzip_coverage(cfg.COV_PATH, cfg.OUT_PATH, 'UMTS')
georef_unired = unzip_coverage(cfg.COV_PATH, cfg.OUT_PATH, 'UNIRED')
georef_nr = unzip_coverage(cfg.COV_PATH, cfg.OUT_PATH, 'NR')

# Convert the dictionary to a JSON string
lte_json_string = json.dumps(georef_lte)
umts_json_string = json.dumps(georef_umts)
unired_json_string = json.dumps(georef_unired)
nr_json_string = json.dumps(georef_nr)

# Get the current date
current_date = datetime.datetime.now().strftime('%Y-%m-%d')

# Guardar diccionarios en la BD
print('Inserting into database...')
with engine.connect() as conn:
    conn.execute(text('DELETE FROM inventario.cov_georef_info'))
    conn.execute(text(
        f"INSERT INTO inventario.cov_georef_info (tech, georef, date) VALUES ('LTE', '{lte_json_string}', '{current_date}')"))
    conn.execute(text(
        f"INSERT INTO inventario.cov_georef_info (tech, georef, date) VALUES ('UMTS', '{umts_json_string}', '{current_date}')"))
    conn.execute(text(
        f"INSERT INTO inventario.cov_georef_info (tech, georef, date) VALUES ('UNIRED', '{unired_json_string}', '{current_date}')"))
    conn.execute(text(
        f"INSERT INTO inventario.cov_georef_info (tech, georef, date) VALUES ('NR', '{nr_json_string}', '{current_date}')"))
    print('Inserted georeferencing dictionaries!')
    conn.commit()
