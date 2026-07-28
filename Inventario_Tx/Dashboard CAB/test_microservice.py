import json
import re
import base64
import xml.etree.ElementTree as ET
import Crypto.Random
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
import requests


import config as cfg
# importamos la función para desencriptar las credenciales
from decrypt import decrypt


def convert_to_hex(text):
    """Convert a text string to its hexadecimal representation."""
    hex_result = ''
    for char in text:
        hex_result += f'{ord(char):02x}'
    return hex_result


def pad_text(text):
    """Pad the text to be a multiple of the AES block size."""
    block_size = 16
    pad_size = block_size - len(text) % block_size
    padding = bytes([pad_size]) * pad_size
    return text + padding


def encrypt_aes(salt, key, iv, text):
    """
    Encrypt the given text using AES in CBC mode with the provided salt, key, and IV.

    Parameters:
    - salt: Hexadecimal string representing the salt.
    - key: Key used for encryption.
    - iv: Initialization Vector for AES.
    - text: Text to be encrypted.

    Returns:
    - Encrypted text as a base64-encoded string.
    """
    iv = bytes.fromhex(convert_to_hex(iv))
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_text = pad_text(text.encode('utf-8'))
    ciphertext = cipher.encrypt(padded_text)
    return salt + base64.b64encode(ciphertext).decode('utf-8')


def get_token():
    salt = Crypto.Random.get_random_bytes(256 // 16).hex()
    key = PBKDF2(decrypt(cfg.OPENSHIFT_KEY), bytes.fromhex(
        salt), dkLen=256 // 8, count=10000)
    auth_iv = decrypt(cfg.OPENSHIFT_KEY_IV)
    grant_type = encrypt_aes(
        salt, key, auth_iv, decrypt(cfg.OPENSHIFT_GRANT_TYPE))
    client_id = encrypt_aes(
        salt, key, auth_iv, decrypt(cfg.OPENSHIFT_CLIENT_ID))
    client_secret = encrypt_aes(
        salt, key, auth_iv, decrypt(cfg.OPENSHIFT_CLIENT_SECRET))
    scope = encrypt_aes(salt, key, auth_iv, "")
    channel = decrypt(cfg.OPENSHIFT_CHANNEL)

    client_credentials_url = 'https://telefonicacolwebsites.com/auth/realms/api-ext-prod/protocol/openid-connect/token'
    post_request = {
        'url': client_credentials_url,
        'method': 'POST',
        'header': {
            'Content-Type': 'application/x-www-form-urlencoded'
        },
        'body': {
            'grant_type': grant_type,
            'client_id': client_id,
            'client_secret': client_secret,
            'scope': scope,
            'channel': channel
        }
    }

    try:
        response = requests.post(
            post_request['url'], headers=post_request['header'], data=post_request['body'], timeout=30)
    except requests.exceptions.Timeout:
        return None
    except requests.exceptions.ProxyError:
        print("Microservices token service proxy error")
        return None

    # Parse the JSON content
    response_data = json.loads(response.text)

    # Extract the access_token
    access_token = response_data.get('access_token')
    print(f'grant_type:{grant_type}')
    print(f'client_id:{client_id}')
    print(f'client_secret:{client_secret}')
    print(f'scope:{scope}')
    print(f'channel:{channel}')
    print(f'Token:{access_token}')



    return access_token


def provision_network_elements(token, subscriber):
    url = cfg.PROV_NETWORK_ELEMENTS
    subscriber = '57' + subscriber

    payload = json.dumps({
        "requestHeader": {
            "NeType": "NONFULL",
            "ReqUser": "SOM"
        },
        "requestParameters": [
            {
                "Parameter": [
                    {
                        "name": "INTERFACE_VERSION",
                        "value": "1"
                    },
                    {
                        "name": "ORIGIN",
                        "value": "1"
                    },
                    {
                        "name": "REQ_OBJ",
                        "value": "1"
                    },
                    {
                        "name": "SERVICE_NAME",
                        "value": "QUERY_VOLTE"
                    },
                    {
                        "name": "MSISDN",
                        "value": subscriber
                    }
                ]
            }
        ]
    })
    headers = {
        'authorization': f'Bearer {token}',
        'destination': 'destination',
        'originator': 'originator',
        'system': 'FS',
        'operation': 'changeNumber',
        'execId': '550e8400-e29b-41d4-a716-446655440001',
        'timestamp': '2014-01-31T09:30:48.233+01:00  ',
        'country': 'co',
        'lang': 'lang',
        'entity': 'entity',
        'subsystem': 'subsystem',
        'userId': 'userId',
        'pid': 'pid',
        'Content-Type': 'application/json',
    }

    try:
        response = requests.request(
            "POST", url, headers=headers, data=payload, verify=False, timeout=30)
        return response
    except requests.exceptions.Timeout:
        print("provision_network_elements timeout error")
        return None
    except requests.exceptions.ProxyError:
        print("provision_network_elements service proxy error")
        return None


def phone_status(token, subscriber):
    url = cfg.PHONE_STATUS

    payload = json.dumps({
        "InputParameters": {
            "ISDN": subscriber
        }
    })
    headers = {
        'authorization': f'Bearer {token}',
        'system': 'OCP',
        'operation': 'microservice',
        'execId': '953fd971-a49f-4dcb-af30-170f73bf8728',
        'timestamp': '2021-09-02T21:24:39.851-05:00',
        'msgType': 'REQUEST',
        'Content-Type': 'application/json',
    }

    try:
        response = requests.request(
            "POST", url, headers=headers, data=payload, verify=False, timeout=30)
        return response
    except requests.exceptions.Timeout:
        print("phone_status service timeout error")
        return None
    except requests.exceptions.ProxyError:
        print("phone_status service proxy error")
        return None


def get_voltetag(json_text):
    # Parse the JSON text
    data = json.loads(json_text)
    # Extract the desired value
    try:
        status_message_id = data['responseHeader']['StatusMessageId']
        if status_message_id == '0':
            return True
    except KeyError:
        return False


def get_cardtype(text):
    # Define the pattern to extract the desired part
    pattern = r'\|ns0:CardType\|\|([^|]+)\|/ns0:CardType\|\|'

    # Use re.search to find the match
    match = re.search(pattern, text)

    # Check if a match is found and extract the result
    if match:
        result = match.group(1)
        return result
    else:
        return "Match not found"


def check_register(text):
    # Define the pattern to extract the desired part
    pattern = r'\|ns0:UE-Register-AtIMS\|\|(.*?)\|'

    # Use re.search to find the match
    match = re.search(pattern, text)

    # Check if there is a match and return the result
    if match:
        result = match.group(1)
        return result
    else:
        return "Match not found"


def parse_response_text(response_text):
    response_json = json.loads(response_text)
    mensaje_text = response_json["WSResult"]["Mensaje"]

    # Remove unnecessary characters from the text
    # Replace wrong format characters
    cleaned_xml = mensaje_text.replace('|ns0:', '<').\
        replace('|/ns0:', '</').\
        replace('||', '>').\
        replace('=\"', '="').\
        replace('\"', '"').\
        replace('Session Transfer Number for SRVCC', '"Session Transfer Number for SRVCC"').\
        replace('&', '_')

    # Wrap the cleaned text with a root element to make it a valid XML
    xml_text = f"<root>{cleaned_xml}</root>"

    # Parse the XML
    root = ET.fromstring(xml_text)

    # Return the formatted XML string
    return root


# Function to recursively print XML elements
def print_element(element, indent=0):
    print("  " * indent + f"{element.tag}: {element.text}")
    for child in element:
        print_element(child, indent + 1)


def get_volte_data(cel_number):
    subs_info = {'timeout': False}

    # Try to get the token up to 3 times
    for _ in range(3):
        prod_token = get_token()
        if prod_token is not None:
            break
    else:
        # If the loop completes without breaking, set timeout to True
        subs_info['timeout'] = True
        return subs_info

    pne_response = provision_network_elements(prod_token, cel_number)
    if pne_response is None:
        subs_info['timeout'] = True
        return subs_info

    ps_response = phone_status(prod_token, cel_number)
    if ps_response is None:
        subs_info['timeout'] = True
        return subs_info

    if pne_response.status_code == 200:
        subs_info['voltetag'] = "TRUE"
    elif pne_response.status_code == 400:
        subs_info['voltetag'] = "FALSE"

    if ps_response.status_code == 200:
        data_ps = json.loads(ps_response.text)
        # Get Valid User, Card Type and Register at IMS
        if data_ps['WSResult']['Codigo'] == 'OK':
            subs_info['valid_user'] = True
            # Parse the XML
            xml_response = parse_response_text(ps_response.text)

            # Find the value of IMSI
            subs_info['imsi'] = xml_response.find(".//IMSI").text

            # Find the value of CardType
            card_type_element = xml_response.find(".//CardType")
            if card_type_element is not None:
                subs_info['cardtype'] = card_type_element.text
            else:
                subs_info['cardtype'] = "No determinado"

            # Find the value of UE Register at IMS
            ims_element = xml_response.find(".//UE-Register-AtIMS")
            if ims_element is not None:
                subs_info['UE-Register-AtIMS'] = ims_element.text
            else:
                subs_info['UE-Register-AtIMS'] = "No determinado"

        elif data_ps['WSResult']['Codigo'] == 'ERROR':
            subs_info['valid_user'] = False
    else:
        subs_info['timeout'] = True
    return subs_info


if __name__ == '__main__':
    CEL = '3174048137'
    info = get_volte_data(CEL)
    print(info)

    # if info['timeout']:
    #     print('No fue posible consultar la línea en este momento')
    # elif not info['valid_user']:
    #     print('Número no pertenece a Movistar')
    # else:
    #     print('cardtype: ', info['cardtype'])
    #     print('voltetag: ', info['voltetag'])
    #     print('UE-Register-AtIMS:', info['UE-Register-AtIMS'])

    # # Parse the XML
    # xml_response = parse_response_text(ps_response.text)
    #  # Print the parsed XML
    # print_element(xml_response)
    # # Save the parsed XML to a file
    # ET.ElementTree(xml_response).write("phone_status_false.xml", encoding="utf-8", xml_declaration=True)
