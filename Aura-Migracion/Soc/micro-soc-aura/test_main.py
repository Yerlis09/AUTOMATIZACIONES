from test_api import *
import json

request = {
    'msisdn': '3173720709', 'complaint_scene': '1', 'complaint_dimension': '0', 
    'start_time': datetime.datetime(2025, 5, 26, 0, 0, tzinfo=datetime.timezone.utc), 
    'end_time': datetime.datetime(2025, 5, 26, 23, 59, 59, 999999, tzinfo=datetime.timezone.utc)}
credentials = {
    'SOC_USER': 'socautomat', 
    'SOC_PASS': 'Mayo.2025', 
    'SOC_API': 'https://10.89.54.97:8443/CCA/webservices/CustomerCareServiceCom'
}

#response = get_soc_complete_events(request, credentials)
#response = get_soc_complete_events(request, credentials)

response = get_soc_general_device_events(request, credentials)
#response = get_soc_summary_events(request, credentials)

with open('data.json', 'w', encoding='utf-8') as f:
    json.dump(response, f, indent=4, ensure_ascii=False)
