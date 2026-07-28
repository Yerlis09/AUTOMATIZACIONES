import time
import datetime
import os
from datetime import datetime, timedelta
import requests
import streamlit as st

import config as cfg
from decrypt import decrypt
import gzip
from io import BytesIO


# Dictionary to map month numbers to Spanish names
month_names = {
    1: 'enero',
    2: 'febrero',
    3: 'marzo',
    4: 'abril',
    5: 'mayo',
    6: 'junio',
    7: 'julio',
    8: 'agosto',
    9: 'septiembre',
    10: 'octubre',
    11: 'noviembre',
    12: 'diciembre'
}


def initiate_export(api_url, request_body):
    try:
        response = requests.post(api_url, json=request_body, timeout=10)

        if response.status_code == 200:
            data = response.json()
            return data  # Return the entire response data
        else:
            print(
                f"Error initiating export: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Request Error: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def check_progress(progress_url):
    try:
        response = requests.get(progress_url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            message = data.get('message')
            progress = float(message.split(':')[-1].strip().replace('%', ''))
            # Cap the progress value at 100%
            progress = min(progress, 100)
            return round(progress)  # Round progress to nearest integer
        else:
            print(
                f"Error checking progress: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Request Error: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def download_data(download_url, credentials):
    try:
        response = requests.post(download_url, json=credentials, timeout=300, stream=True)

        print(f"Status: {response.status_code}")
        print(f"Content-Type: {response.headers.get('Content-Type')}")
        print(f"Content-Length: {response.headers.get('Content-Length')}")

        if response.status_code != 200:
            print(f"Error downloading data: {response.status_code}")
            print(response.text[:500])
            return None

        data = response.content
        # VALIDAR GZIP
        try:
            with gzip.GzipFile(fileobj=BytesIO(data)) as gz:
                gz.read(1)

            print("GZIP válido")
            return data
        
        except Exception as e:
            print(f"GZIP inválido: {e}")

            # Mostrar primeros bytes para diagnóstico
            print(data[:500])

            return None

    except requests.exceptions.RequestException as e:
        print(f"Request Error: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None



def export_to_json(json_filename, data):
    try:
        with open(json_filename, 'w', encoding='utf-8') as json_file:
            json_file.write(data)
        print(f"Data exported to {json_filename} successfully.")
    except Exception as e:
        print(f"Error exporting data to JSON: {e}")


def export_to_csv(csv_filename, data):
    # Open a CSV file for writing
    with open(csv_filename, mode='w', encoding='utf-8') as file:
        # Write the string directly to the file
        file.write(data)

    print("CSV file created successfully!")


def download_medux_file(single_date, db_name, schema, output_format='csv'):
    # Get the corresponding Spanish month name from the dictionary
    month_name = month_names[int(single_date[-5:-3])]
    folder_path = f'{cfg.DOWNLOAD_PATH}/{schema}/{month_name}_{single_date[0:4]}'
    dst_path = f'{folder_path}/{single_date}.csv.gz'
    single_date = datetime.strptime(single_date, '%Y-%m-%d')

    # Convert date to Unix timestamp in milliseconds
    timestamp_from = int(single_date.timestamp() * 1000)
    timestamp_to = int(
        (single_date + timedelta(days=1)).timestamp() * 1000) - 1
    # Initiate export for the current day
    request_body = {
        "username": decrypt(st.secrets.medux_credentials.MEDUX_USER),
        "password": decrypt(st.secrets.medux_credentials.MEDUX_PASSWORD),
        "timestampFrom": timestamp_from,
        "timestampTo": timestamp_to,
        "index": db_name,
        "output": output_format,
        "rat": ["4G"],
        "limit": 10000000,
        # "fieldsToExports" :
    }
    export_response = initiate_export(cfg.INITIATE_API_URL, request_body)

    if export_response is not None and 'id' in export_response:
        export_id = export_response['id']
        print(
            f"Export initiated successfully for {single_date.strftime('%Y-%m-%d %H:%M:%S')}. Export ID: {export_id}")

        # Check progress and download data
        progress_url = f"{cfg.INITIATE_API_URL}/progress/{export_id}"
        while True:
            progress = check_progress(progress_url)
            if progress is None:
                print("Failed to check progress.")
                return None, None
            if progress == 100:
                print("Export completed.")
                # Download data using export ID and credentials
                url = f"{cfg.INITIATE_API_URL}/download/{export_id}"
                credentials = {
                    "username": decrypt(st.secrets.medux_credentials.MEDUX_USER),
                    "password": decrypt(st.secrets.medux_credentials.MEDUX_PASSWORD)
                }
                data = download_data(url, credentials)

                if data is not None:
                    if not os.path.exists(folder_path):
                        os.makedirs(folder_path)
                    # Export data to CSV file
                    if not os.path.exists(folder_path):
                        os.makedirs(folder_path)

                    with open(dst_path, 'wb') as f:
                        f.write(data)

                    print(f"Archivo descargado correctamente: {dst_path}")
                    return dst_path, month_name


                print("Failed to download data.")
                return None, None

            print(f"Progress: {progress}%")
            # Wait for 10 seconds before checking progress again
            time.sleep(10)
    else:
        print(
            f"Failed to initiate export for {single_date.strftime('%Y-%m-%d %H:%M:%S')}.")
        return None, None


if __name__ == "__main__":
    # Start and end date for the export range
    # Year, month, day, hour, minute
    START_DATE_TEST = '2026-04-27'
    END_DATE_TEST = '2026-05-06'
    REMOTE_DB = 'co_v3_speedtest_telefonica'
    LOCAL_DB = 'Medux'

    # Convert the strings to datetime objects
    START_DATE_TEST = datetime.strptime(START_DATE_TEST, '%Y-%m-%d')
    END_DATE_TEST = datetime.strptime(END_DATE_TEST, '%Y-%m-%d')

    # Generate the list of dates
    date_list = [(START_DATE_TEST + timedelta(days=x)).strftime('%Y-%m-%d')
                 for x in range((END_DATE_TEST - START_DATE_TEST).days + 1)]

    # Iterate over each day and initiate export
    for date in date_list:
        f_path, month = download_medux_file(date, REMOTE_DB, LOCAL_DB)
        if f_path:
            print(f_path)
