import datetime
import os
from zipfile import ZipFile
import json
from bs4 import BeautifulSoup
from sqlalchemy import create_engine, text
from azure.storage.blob import BlobServiceClient
import config as cfg   
from decrypt import decrypt

# Azure Configuration
AZURE_CONNECTION_STRING = "DefaultEndpointsProtocol=https;AccountName=aprodaurasa01;AccountKey=sGuFgpodT0Gzih4SUycLsfTU8hspeP4Hn0NcC7EUVh3kdr6Iz6g3u9r5hJPitx80rGa5Bf895c0L+AStt/G0fw==;EndpointSuffix=core.windows.net"
if not AZURE_CONNECTION_STRING:
    raise ValueError("La variable de entorno AZURE_CONNECTION_STRING no está definida. Por favor configúrela antes de ejecutar.")
CONTAINER_NAME = "coberturamovil"

# Create a database connection using SQLAlchemy
engine = create_engine(
    f"""postgresql://{decrypt(cfg.DB_USER)}:{decrypt(cfg.DB_PASS)}@{cfg.HOST}:{cfg.PORT}/{cfg.DATABASE}""")


def unzip_coverage(in_path, out_path, tech):
    # Initialize BlobServiceClient
    blob_service_client = BlobServiceClient.from_connection_string(AZURE_CONNECTION_STRING)
    container_client = blob_service_client.get_container_client(CONTAINER_NAME)
    
    try:
        if not container_client.exists():
            container_client.create_container()
    except Exception as e:
        print(f"Error extracting container information (it may already exist or connection failed): {e}")

    georef = {}
    files = os.listdir(in_path + tech + '/')
    for file in files:
        # print(file)
        kmz = ZipFile(in_path + tech + '/' + file, 'r')
        print(f"Processing {file[:-4]} -> Azure Blob Storage")
        
        # Upload files to Azure
        for name in kmz.namelist():
            blob_path = f"coverage_images/{tech}/{file[:-4]}/{name}"
            try:
                with kmz.open(name) as f:
                    data = f.read()
                    blob_client = container_client.get_blob_client(blob_path)
                    blob_client.upload_blob(data, overwrite=True)
                    print(f"   [OK] {name}")
            except Exception as e:
                print(f"Failed to upload {blob_path}: {e}")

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
