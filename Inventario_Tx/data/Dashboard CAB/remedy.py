
import json
import sys
import re
import requests
import time

import config as cfg
from decrypt import decrypt


inc_status = {
    'Cerrado': 'Closed',
    'Asignado': 'Assigned',
    'Cancelado': 'Cancelled',
    'En curso': 'In Progress',
    'Resuelto': 'Resolved'
}

status_reason = {
    'Seg. de cliente necesario': 'Customer Follow-Up Required',
    'Resolución autom. notificada': 'Automated Resolution Reported',
    'Solucionado con Optimización': 'Solved with Optimization',
    'Proyecto Requerido': 'Project Required',
    'Futura mejora': 'Future Enhancement',
    'Acción adicional innecesaria': 'No Further Action Required'
}


def remedy_login(max_retries=3):
    payload = {
        "values": {
            "username": decrypt(cfg.REMEDY_USER),
            "password": decrypt(cfg.REMEDY_PASS),
        }
    }

    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0 Win64 x64)',
    }

    for _ in range(max_retries):
        try:
            response = requests.post(
                url=cfg.REMEDY_URL_LOGIN, headers=headers, data=json.dumps(payload, indent=4), timeout=10)
            data_login = response.json()  # Parse the JSON response

            if response.status_code == 200:
                # Extract the "values" value
                token_key = data_login["values"]
                return token_key, None
            elif response.status_code == 401:
                error_msg = data_login.get("title", "Unauthorized access")
                return None, error_msg
            else:
                error_msg = f"Remedy Login Error: {response.status_code} - {response.text}"
                return None, error_msg

        except requests.exceptions.Timeout:
            error_msg = "Remedy Login Timeout"
        except requests.exceptions.ProxyError:
            error_msg = "Remedy Login Proxy Error"

        # Optional: Wait before retrying
        time.sleep(2)  # wait 2 seconds before the next retry

    # If all retries fail, return the last error message
    return None, error_msg


def remedy_get_info(token_key, incident):
    payload = {
        "values": {
            "ServicesNumber (CRQ WO INC)": incident
        }
    }

    headers = {
        'Authorization': token_key,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0 Win64 x64)',
    }

    try:
        response = requests.request(
            "POST", url=cfg.REMEDY_GETINFO_ENDPOINT, headers=headers, data=json.dumps(payload, indent=4), timeout=15)
        data_inc = json.loads(response.text)  # Parse the JSON string
        if response.status_code == 200:
            # Extract the "values" value
            if len(data_inc["values"]["entries"]) > 0:
                info = data_inc["values"]["entries"][0]["values"]
                return info, None
            else:
                error_msg = "Incident not found"
                return None, error_msg
        elif response.status_code == 500:
            error_msg = "Invalid Token"
            return None, error_msg
        else:
            error_msg = "Remedy Get InfoError: " + \
                str(response.status_code) + " - " + response.text
            return None, error_msg
    except requests.exceptions.Timeout:
        error_msg = "Remedy Get Info Timeout"
        return None, error_msg
    except requests.exceptions.ProxyError:
        error_msg = "Remedy Get Info Proxy Error"
        return None, error_msg


def remedy_add_note(token_key, incident, note):
    payload = {
        "values": {
            "Incident Number": incident,
            "Notes": {
                "Work Log Type": "General Information",
                "Detailed Description": note
            }
        }
    }

    headers = {
        'Authorization': token_key,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0 Win64 x64)',
    }

    try:
        response = requests.request(
            "PUT", url=cfg.REMEDY_UPDATE_ENDPOINT, headers=headers, data=json.dumps(payload, indent=4), timeout=10)
        if response.status_code == 200:
            update_msg = "Incident updated successfully"
        elif response.status_code == 500:
            update_msg = "Invalid Token"
        else:
            update_msg = "Error: " + \
                str(response.status_code) + " - " + response.text
        return update_msg
    except requests.exceptions.Timeout:
        update_msg = "Remedy Update Timeout"
        return update_msg
    except requests.exceptions.ProxyError:
        update_msg = "Remedy Update Proxy Error"
        return update_msg


def remedy_resolve_inc(token_key, incident, resolution_note, reason):
    payload = {
        "values": {
            "Incident Number": incident,
            "Status_Reason": status_reason[reason],
            "Resolution": resolution_note,
            "Status": inc_status['Resuelto']
        }
    }

    headers = {
        'Authorization': token_key,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0 Win64 x64)',
    }

    try:
        response = requests.request(
            "PUT", url=cfg.REMEDY_UPDATE_ENDPOINT, headers=headers, data=json.dumps(payload, indent=4), timeout=30)
        if response.status_code == 200:
            resolve_msg = "Incident Resolved successfully"
        elif response.status_code == 500:
            resolve_msg = "Invalid Token"
        else:
            resolve_msg = "Error: " + \
                str(response.status_code) + " - " + response.text
        return response.status_code, resolve_msg
    except requests.exceptions.Timeout:
        resolve_msg = "Remedy Resolve Timeout"
        return None, resolve_msg
    except requests.exceptions.ProxyError:
        resolve_msg = "Remedy Resolve Proxy Error"
        return None, resolve_msg


def remedy_get_status(token_key, incident):
    incident_info, msg = remedy_get_info(token_key, incident)
    if incident_info is None:
        print(msg)
        return None

    status = incident_info["Status"]
    return status


# Function to extract latitude and longitude using regex
def extract_coordinates(text_string):
    # Regular expressions for latitude and longitude validation
    latitude_pattern = r"^([+-]?)(90(\.\d+)?|[1-8]?\d(\.\d+)?)$"
    longitude_pattern = r"^([+-]?)(180(\.\d+)?|1[0-7]\d(\.\d+)?|\d{1,2}(\.\d+)?)$"
    lat_long_matches = re.findall(r'(-?\d+\.\d+)', text_string)
    if len(lat_long_matches) >= 2:
        lat_str = lat_long_matches[0]
        lon_str = lat_long_matches[1]
        if re.match(latitude_pattern, lat_str) and re.match(longitude_pattern, lon_str):
            return lat_str, lon_str
    return None, None


# Define a function to extract customer name
def extract_customer_name_and_line(text_string):
    # Regex pattern to match the customer's name (case-insensitive for 'Cliente')
    pattern_customer_name = r"Nombre del [cC]liente:\s+(.+)"

    # Regex pattern to match the line that presents the failure (including both patterns)
    pattern_phone_number = r"(?:Numero celular que presenta la falla|Linea que presenta la falla):\s+(\d+)"

    # Extract the customer's name using the pattern
    match_cname = re.search(pattern_customer_name, text_string)
    match_pnumber = re.search(pattern_phone_number, text_string)

    customer_name = ''
    phone_number = ''
    # If a match is found, extract the name and phone number
    if match_cname:
        customer_name = match_cname.group(1)
    if match_pnumber:
        phone_number = match_pnumber.group(1)

    return customer_name, phone_number


# Function to split text based on delimiter to extrac "Tipificación" and "Originador"
def split_text(text_string):
    if '-' in text_string:
        return [part.strip() for part in text_string.split('-', 1)]
    if '=>' in text_string:
        return [part.strip() for part in text_string.split('=>', 1)]
    return [text_string.strip(), '']


if __name__ == "__main__":
    INC = "INC000004806575"
    token, login_msg = remedy_login()

    if token is None:
        print(login_msg)
        sys.exit(0)

    print(remedy_get_status(token, INC))

    inc_info, info_msg = remedy_get_info(token, INC)
    if inc_info is None:
        print(info_msg)
        sys.exit(0)
    print(type(inc_info))

    TEST_NOTE = "Nota de prueba 5"
    note_response = remedy_add_note(token, INC, TEST_NOTE)
    print(note_response)

    # TEST_RESOLUTION = "Nota de resolució́n de prueba"
    # TEST_STATUS_REASON = "Proyecto Requerido"
    # res_code, res_msg = remedy_resolve_inc(
    #     token, INC, TEST_RESOLUTION, TEST_STATUS_REASON)
    # if res_code is None:
    #     print(res_msg)
    #     sys.exit(0)
    # print(res_msg)
