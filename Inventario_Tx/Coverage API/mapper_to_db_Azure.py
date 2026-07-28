import glob
import os
import urllib.request
import pandas as pd
import requests
from bs4 import BeautifulSoup
from sqlalchemy import create_engine, text


import config as cfg    # importamos las variables de config
# importamos la función para desencriptar las credenciales
from decrypt import decrypt


# Create a database connection using SQLAlchemy
engine = create_engine(
    f"postgresql://{decrypt(cfg.DB_USER)}:{decrypt(cfg.DB_PASS)}@{cfg.HOST}:{cfg.PORT}/{cfg.DATABASE}")

print(f"postgresql://{decrypt(cfg.DB_USER)}:{decrypt(cfg.DB_PASS)}@{cfg.HOST}:{cfg.PORT}/{cfg.DATABASE}")


def download_mapper(url, dest_folder, regional):
    """Download the Latest Mapper"""
    try:
        page = requests.get(url, timeout=10)
    except requests.exceptions.ConnectTimeout:
        print('Error Downloading Mapper: Timeout')
        return None
    data = page.text
    soup = BeautifulSoup(data, features="html.parser")

    mapper_links = []
    for link in soup.find_all('a'):
        mapper_links.append(link.get('href'))

    prefix = f'.//Mapper_{regional}'  # Prefix to filter list
    # Delete duplicates in list
    mapper_links = list(dict.fromkeys(mapper_links))
    mapper_links = list(filter(lambda x: x.startswith(prefix), mapper_links))

    # Download Mapper file
    source = url + max(mapper_links)[2:]
    print(f'Descargando "{max(mapper_links)[3:]}"')
    destination = dest_folder + max(mapper_links)[3:]
    urllib.request.urlretrieve(source, destination)
    print('Download finished!')
    return None


def insert_mapper_to_database():
    # Cargar el último Mapper encontrado en la carpeta ./datasets/mapper/
    newest_mapper = max(glob.iglob(
        './datasets/mapper/*.xlsx'), key=os.path.getctime)
    fecha_mapper = newest_mapper[34:44]

    # Abrir conexión con la BD Postgres
    with engine.connect() as conn:
        query = "SELECT MAX(date) FROM inventario.log_mapper"
        result = conn.execute(text(query))
        fecha_mapper_bd = result.fetchone()[0]
    
    newest_mapper = r"datasets\mapper\Mapper_Nacional_2025-04-06.xlsx"

    if fecha_mapper_bd != fecha_mapper:
        # Importar el mapper nacional
        mapper = pd.read_excel(newest_mapper)

        with engine.connect() as conn:
            mapper.columns = mapper.columns.str.replace(' ', '_')
            mapper.columns = mapper.columns.str.lower()
            # Guardar mapper nacional
            mapper.to_sql(name='mapper_nacional', schema='inventario',
                          con=conn, if_exists='replace', index=False)

            query_insert = f"""INSERT INTO inventario.log_mapper
            VALUES ('Mapper_Nacional_{fecha_mapper}.xlsx', '{fecha_mapper}')"""
            conn.execute(text(query_insert))
            conn.commit()
            print('Mapper actualizado exitosamente!')
    else:
        print('No se encontro un archivo mapper mas reciente que el cargado en la DB')


if __name__ == '__main__':
    DEST_MAPPER = './datasets/mapper/'
    #download_mapper(cfg.URL_MAPPER, DEST_MAPPER, 'Nacional')
    insert_mapper_to_database()
