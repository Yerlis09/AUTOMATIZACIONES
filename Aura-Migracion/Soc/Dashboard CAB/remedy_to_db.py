from datetime import datetime, timedelta
import glob
import os
import pandas as pd
from sqlalchemy import create_engine, text
from azure.storage.filedatalake import DataLakeServiceClient, DataLakeDirectoryClient

import config as cfg
from decrypt import decrypt
import remedy as rmdy


# Create connection to PostgreSQL
engine = create_engine(
    f'postgresql://{decrypt(cfg.DB_USER)}:{decrypt(cfg.DB_PASS)}@{cfg.HOST}:{cfg.PORT}/{cfg.DATABASE}')
current_date = datetime.now().strftime('%Y-%m-%d')
yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')


def download_file_from_directory(dir_client: DataLakeDirectoryClient, local_path: str, file_name: str):
    """Download a file from an Azure Data Lake directory to a local path"""

    file_client = dir_client.get_file_client(file_name)
    final_filename = f'{file_name[:-5]}_{current_date}.xlsx'

    with open(file=os.path.join(local_path, final_filename), mode="wb") as local_file:
        print(f'Downloading file: {final_filename}')
        download = file_client.download_file()
        local_file.write(download.readall())
        local_file.close()
        print('Download Finished!')
    return final_filename


def get_new_assigned_incidents(new_inc_df, db_incidents):
    new_inc_df = new_inc_df.merge(
        db_incidents, on='numero_incidente', how='left')
    # Select the desired columns, excluding duplicate columns from new_inc_file
    new_inc_df = new_inc_df[[
        col for col in new_inc_df.columns if not col.endswith('_y')]]
    new_inc_df.columns = new_inc_df.columns.str.replace('_x', '')

    # Get the unique incident numbers from db_incidents
    db_incidents_incidents = set(db_incidents["numero_incidente"])
    # Get the unique incident numbers from new_inc_file
    new_inc_file_incidents = set(new_inc_df["numero_incidente"])
    # Find the incidents that are only in db_incidents
    not_in_file2 = db_incidents_incidents - new_inc_file_incidents

    # Filter records that are only in db_incidents
    reassigned_incidents = db_incidents[db_incidents['numero_incidente'].isin(
        not_in_file2)]

    # Add records that are not in new_inc_file
    new_inc_df = pd.concat(
        [new_inc_df, reassigned_incidents], ignore_index=True)

    # Update the status of the reassigned incidents in new_inc_file
    new_inc_df.loc[new_inc_df["numero_incidente"].isin(
        reassigned_incidents["numero_incidente"].tolist()), "estado"] = 7

    # Add a new column with the date of the previous file for reassigned incidents
    new_inc_df.loc[new_inc_df["numero_incidente"].isin(
        reassigned_incidents["numero_incidente"].tolist()), "fecha_reasignado"] = yesterday

    # Filter out new incidents
    new_incidents = new_inc_df[~new_inc_df["numero_incidente"].isin(
        db_incidents["numero_incidente"])].copy()

    # Add a new column with the date of the previous file for new incidents
    new_incidents["fecha_escalado"] = yesterday

    # Add empty "Date" column to records already in db_incidents
    existing_incidents = new_inc_df[new_inc_df["numero_incidente"].isin(
        db_incidents["numero_incidente"])].copy()

    # Concatenate the dataframes
    result_df = pd.concat(
        [existing_incidents, new_incidents], ignore_index=True)
    return result_df


if __name__ == '__main__':
    # Create a DataLakeServiceClient object which will be used to create a file system client
    # The SAS token string can be passed in as credential param or appended to the account URL
    service_client = DataLakeServiceClient(cfg.DFS_ENDPOINT, cfg.SAS_TOKEN)
    # Create a DataLakeDirectoryClient object for the directory
    directory_client = service_client.get_directory_client(
        file_system=cfg.CONTAINER_NAME, directory=cfg.PATH)

    LOCAL_PATH = './datasets/remedy'
    FILE_NAME = 'REMEDY_REPORTE_INGENIERIA_RF.xlsx'

    # Download the file from the directory to the local path
    saved_filename = download_file_from_directory(
        directory_client, LOCAL_PATH, FILE_NAME)

    newest_remedy_file = max(glob.iglob(
        './datasets/remedy/*.xlsx'), key=os.path.getctime)

    new_inc_file = pd.read_excel(newest_remedy_file)

    # Establish a connection and execute the query
    with engine.connect() as connection:
        # Execute a SELECT query to retrieve data from your table
        query = connection.execute(text("SELECT * FROM cab.estados"))

        # Fetch all rows from the result set
        rows = query.fetchall()
    estado = {name: id for id, name in rows}

    with engine.connect() as connection:
        # Execute a SELECT query to retrieve data from your table
        query = connection.execute(text("SELECT * FROM cab.grupos"))

        # Fetch all rows from the result set
        rows = query.fetchall()
    grupos = {name: id for id, name in rows}

    # Get assigned incidents day resume
    assigned = new_inc_file[new_inc_file.ESTADO.isin(['Asignado', 'Pendiente', 'En curso'])].groupby(
        'GRUPO_ASIGNADO')['NUMERO_INCIDENTE'].count().reset_index(name='cantidad')
    assigned['fecha'] = yesterday
    assigned['GRUPO_ASIGNADO'] = assigned['GRUPO_ASIGNADO'].map(grupos)
    assigned.columns = assigned.columns.str.lower()

    # Apply the function to create new columns
    new_inc_file['latitud'], new_inc_file['longitud'] = zip(
        *new_inc_file['NOTAS'].apply(rmdy.extract_coordinates))

    # Apply the function to create a new column with customer name
    new_inc_file['cliente'] = new_inc_file['NOTAS'].apply(
        rmdy.extract_customer_name)

    new_inc_file[['tipificacion', 'originador']] = pd.DataFrame(
        new_inc_file['RESUMEN'].apply(rmdy.split_text).tolist(), index=new_inc_file.index)

    new_inc_file['GRUPO_ASIGNADO'] = new_inc_file['GRUPO_ASIGNADO'].map(grupos)
    new_inc_file['ESTADO'] = new_inc_file['ESTADO'].map(estado)
    new_inc_file.columns = new_inc_file.columns.str.lower()

    new_inc_file['latitud'] = pd.to_numeric(
        new_inc_file['latitud'], errors='coerce')
    new_inc_file['longitud'] = pd.to_numeric(
        new_inc_file['longitud'], errors='coerce')

    # Apply the function to set negative longitude values between 66 and 82
    new_inc_file['longitud'] = new_inc_file['longitud'].apply(
        lambda x: -x if 66 <= x <= 82 else x)

    # Get actual incidents
    with engine.connect() as connection:
        db_incidentes = pd.read_sql_query(
            text("SELECT * FROM cab.incidentes"), connection)

    new_inc_file.columns = new_inc_file.columns.str.lower()
    df_new = get_new_assigned_incidents(new_inc_file, db_incidentes)

    # Insert DataFrame into PostgreSQL
    print('Inserting into Database....')

    df_new.to_sql(name='incidentes', schema='cab', con=engine,
                  if_exists='replace', index=False)

    with engine.connect() as conn:
        query_insert = f"""INSERT INTO cab.log_incidentes
            VALUES ('{datetime.now()}', '{saved_filename}')"""
        conn.execute(text(query_insert))
        conn.commit()

    # Adding assigned incidents resume to table 'assigned_inc' in the database
    assigned.to_sql(name='assigned_inc', schema='cab', con=engine,
                    if_exists='append', index=False)

    print('Insert Finished!')
