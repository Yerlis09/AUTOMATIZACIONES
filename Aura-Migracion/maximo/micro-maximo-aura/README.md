# 🛰️ micro-maximo-aura

Microservicio de consulta de incidentes y reporte de desempeño AC-BT/BC-BT desde la plataforma **Maximo**. Implementado con **Django REST Framework** siguiendo buenas prácticas de diseño, modularidad y pruebas automatizadas.

---

## 📂 Estructura

```bash
micro-maximo-aura/
├── apps/
│   └── maximo/
│       ├── views.py              # Endpoints DRF.
│       ├── services/
│       │   └── maximo_api.py     # Lógica de integración con Maximo
│       ├── serializers.py        # Validación de entrada
│       └── test/                 # Pruebas unitarias con APITestCase
│           ├── test_maximo.py
│           └── test_acbt.py
├── manage.py
├── requirements.txt
└── micro_maximo_aura/
    ├── settings/
    │   ├── dev.py
    │   └── test_local.py
    └── utils/
        └── crypto_tool.py
```

---

## 🚀 Endpoints Disponibles

### `POST /maximo/api/incidents/`

Consulta incidentes de tipo **PERFORMANCE** u **OUTAGE** de los últimos 3 meses para un listado de CINUMs.

**Body de Ejemplo:**

```json
{
  "cinums": ["MLB_TVIC_510925_008", "MLQ_TCAR_530310"]
}
```

**Respuesta exitosa:**

```json
[
  {
    "Articulo": "MLQ_TCAR_530310",
    "Ticket": "INC000008558303",
    "Estado": "ESCALATED",
    "Descripción": "Falla en celda",
    "Fecha Inicio": "2024-12-10T13:45:00",
    "Tipo": "FALLAS \\ OUTAGE"
  }
]
```

---

### `POST /maximo/api/acbt/`

Consulta las celdas que cumplen con condiciones **AC-BT** (Alta Carga y Bajo Throughput) o **BC-BT**.

**Body de Ejemplo:**

```json
{
  "cinums_voz": ["CELDA1_VOZ"],
  "cinums_datos": ["CELDA2_DATOS"]
}
```

**Respuesta exitosa:**

```json
[
  {
    "Semana": 18.0,
    "Celda": "CELDA2_DATOS",
    "Servidora": "Datos",
    "Users RRC Conn (Avg)": 110.6,
    "Tph Cell DL (Mbps)": 13.9,
    "PRB DL Avail": 50.0,
    "PRB DL Used": 49.6,
    "CQI": 9.0,
    "Banda-BW": "850_10",
    "AC-BT": true,
    "BC-BT": false
  }
]
```

---

## ⚙️ Ejecución de pruebas

```bash
uv run manage.py test apps.maximo.test.test_maximo --settings=micro_maximo_aura.settings.test_local --keepdb
```

---

## 🧪 Cobertura de pruebas

- `test_maximo.py`: pruebas del endpoint `/incidents/`
- `test_acbt.py`: pruebas del endpoint `/acbt/`
- Uso de `unittest.mock.patch` para mockear servicios externos.
- Validación de respuestas 200, errores de entrada y cobertura completa de flujos.

---

## 🔒 Seguridad

- Desactivación de proxies en llamadas externas (`requests`)
- Uso de desencriptación segura para credenciales (`crypto_tool.decrypt`)
- Filtro estricto de incidentes por fecha y tipo.

---

## 📌 Notas adicionales

- Las fechas de incidentes son **normalizadas a ISO sin zona horaria**.
- Si no se encuentran incidentes o datos válidos, el endpoint responde con:
  ```json
  {
    "detail": "not found"
  }
  ```

---

## 🔗 Repositorio

https://dev.azure.com/CelulaAIOPSredes/Casos_de_abonado/_git/micro-remedy-aura
