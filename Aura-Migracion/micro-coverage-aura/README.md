# Microservicio de Cobertura Aura.

Este microservicio en Django expone un endpoint para procesar cobertura de señal móvil a partir de coordenadas o archivos de coordenadas.

Repositorio: [https://dev.azure.com/CelulaAIOPSredes/Casos_de_abonado/\_git/micro-coverage-aura](https://dev.azure.com/CelulaAIOPSredes/Casos_de_abonado/_git/micro-coverage-aura)

---

## Descripción

Microservicio en Django/DRF que:

- Procesa un archivo CSV/XLSX con coordenadas GPS y tecnologías (`LTE`, `UMTS`, `NR`, `UNIRED`, `OG`).
- Calcula la cobertura y nivel de señal a partir de capas ráster georreferenciadas.
- Devuelve:

  - Para coordenadas puntuales: un GeoJSON con polígonos de sector y mensaje de cobertura.
  - Para archivo con múltiples puntos: tabla con cobertura por tecnología.

## Instalación y Entorno

Clonar el repositorio e instalar dependencias:

```bash
git clone https://dev.azure.com/CelulaAIOPSredes/Casos_de_abonado/_git/micro-coverage-aura
cd micro-coverage-aura
uv sync
```

### Variables de entorno para GDAL/GEOS

En `settings/base.py` (o `.env`):

```python
GDAL_LIBRARY_PATH = r"C:/gdalwin/bin/gdal305.dll"
GEOS_LIBRARY_PATH = r"C:/gdalwin/bin/geos_c.dll"
os.environ.setdefault("PROJ_LIB", r"C:/gdalwin/bin/proj9/share")
```

Asegúrate de tener las librerías GDAL/GEOS instaladas en `C:/gdalwin/bin/`.

---

## Dependencias

```toml
[tool.poetry.dependencies]
python = ">=3.12"
Django = ">=5.2.1"
djangorestframework = ">=3.16.0"
psycopg2-binary = ">=2.9.10"
geopy = ">=2.4.1"
openpyxl = ">=3.1.5"
Pillow = "*"
```

```toml
[tool.poetry.dev-dependencies]
bandit , flake8, pre-commit, pylint
```

## API

### Endpoint

```
POST {{BASE_URL}}/coverage/api/process/
```

#### Campos (form-data o JSON)

| Campo     | Tipo      | Requerido si...                   | Descripción                                  |
| --------- | --------- | --------------------------------- | -------------------------------------------- |
| file      | file      | envías `tech_list` y deseas batch | CSV/XLSX con columnas `latitude`/`longitude` |
| tech_list | JSON list | envías `file`                     | Lista de tecnologías: `["LTE","UMTS"]`       |
| latitude  | float     | no envías `file`                  | Latitud del punto singular                   |
| longitude | float     | no envías `file`                  | Longitud del punto singular                  |

### Ejemplo 1: Punto único (GeoJSON)

**Request (form-data)**

```
latitude: 4.68183
longitude: -74.1197
```

**Response**

```json
{
  "LTE": {
    "type": "FeatureCollection",
    "features": [
      {
        "type": "Feature",
        "geometry": { "type": "Polygon", "coordinates": [[[...]]] },
        "color": "#FFA500",
        "Distancia (mt)": 343.11,
        "properties": {
          "Sector": "L_BOG-001774_081",
          "Nombre": "SAN IGNACIO BOGOTA",
          "Estado": "OPERATING",
          "Latitud": 4.67868,
          "Longitud": -74.115,
          "Tecnologia": "LTE",
          "Banda": "850 (2575.0)",
          "PCI": "493",
          "TE": "10",
          "TM": "0",
          "Azimut": 120,
          "Centro Rad": "23",
          "Altura SNM": "2548"
        }
      }
    ],
    "coverage_message": "Excelente: RSRP(dBm) >= -90"
  }
}
```

### Ejemplo 2: Batch desde archivo

**Request (form-data)**

```
file: sites.csv
tech_list: ["NR","UNIRED","LTE","UMTS"]
```

**Response**

```json
[
  {
    "key": "item1",
    "latitude": 4.62683,
    "longitude": -74.1378,
    "NR_coverage": "Regular",
    "NR_signal_level": "-110 <= RSRP(dBm) < -100",
    "UNIRED_coverage": "Excelente",
    "LTE_coverage": "Excelente",
    "UMTS_coverage": "Excelente"
  },
  { ... }
]
```

### Códigos de error

| Código | Descripción                               |
| ------ | ----------------------------------------- |
| 400    | Payload inválido (serializer, ValueError) |
| 500    | Error interno genérico                    |

---

## Pruebas Unitarias

```bash
uv run manage.py test app.coverage_api.test.test_coverage --settings=micro_coverage_aura.settings.test_local --keepdb
```

Ejemplos en `app/coverage_api/test/test_coverage.py`.

---

## Buenas Prácticas

- Manejo excepciones.
- Carga en streaming con `iterator(chunk_size)` para grandes tablas.
- Índices en PostgreSQL:

  - Índice funcional `CAST(sector AS integer) WHERE ...` en `mapper_nacional`.
