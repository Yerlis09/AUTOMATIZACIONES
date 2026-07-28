# Database
HOST = 'aprodinterferenciasdb.postgres.database.azure.com'
DATABASE = 'interferencias'
PORT = 5432
DB_USER = 'gAAAAABl2j9QbvQwGYVtO1aI_AlzS4V8P9gdEyQevf2x9-Mbih5TrwcE6rdp5ejlmvHE91Jq5j6HEXHOn0B7Ui3cuOalq4PyYg=='
DB_PASS = 'gAAAAABl2j9QONP7Js06dlpV5MBcZS7YBlXYVeNYn4KBNolbaiVntvXNoHbJni8EPo-ZfL-VecK92hZ7PpjIQchWkwlfP8QCng=='

# Mapbox API
MAPBOX = 'gAAAAABl2j9QnZFYBkF17gMhtT6A142OrIlwwPVUzj98e6kvtCnGS8ktKZTOqTUZVLaVYzl63HiAFT8duUzGuiBI7x3ejmZjCxQ-4vSVVfpvW\
    rXQWim1bk9yXBKODLkdpConPeV_240xdN9GGOuk0EBu2VTF9Aq0wZ_3u4qbr1DW_VASPo8TjcTvsA4ULK3hvULt9vVyIjpR'

# Mapper URL
URL_MAPPER = 'http://10.80.96.38/kpi/files/mapper/'

# Tematico cobertura
cov_color = {'Excelente,RSRP(dBm) >= -90,RSCP(dBm) >= -85, 1': [(0, 128, 0, 255), (0, 128, 1, 255), (0, 129, 1, 255),
                                                                (18, 128, 0, 255), (0, 255, 0, 255)],
             'Bueno,-100 <= RSRP(dBm) < -90,-95 <= RSCP(dBm) < -85, 2': [(255, 255, 0, 255), (254, 254, 0, 255)],
             'Regular,-110 <= RSRP(dBm) < -100,-105 <= RSCP(dBm) < -95, 3': [(255, 128, 0, 255), (255, 129, 0, 255),
                                                                             (255, 170, 0, 255), (
                 255, 192, 0, 255),
    (255, 192, 1, 255)],
    'Deficiente,-115 <= RSRP(dBm) < -110,-110 <= RSCP(dBm) < -105, 4': [(255, 0, 0, 255)],
    'No se garantiza,RSRP(dBm) < -115,RSCP(dBm) < -110, 5': [(255, 255, 255, 0)]}

# Variables Cobertura
RADIO = 5  # Radio en kilometros para cálculo de sitios cercanos e imagen de predicción
RADIO_PRED = 30  # Radio en kilometros para cálculo de predicción
COV_PATH = 'F:/Cobertura_Movil/kmz/'
OUT_PATH = 'F:/Cobertura_Movil/coverage_images/'
reg_path_dif = ['noroccidente-lte', 'noroccidente-umts',
                'norcaribe-lte', 'norcaribe-umts']
reg_concat_list = ['noroccidente-lte', 'noroccidente-umts',
                   'ejecafetaro-lte', 'ejecafetero-umts',
                   'suroccidente-lte', 'suroccidente-umts'
                   'bogota-lte', 'bogota-umts']
