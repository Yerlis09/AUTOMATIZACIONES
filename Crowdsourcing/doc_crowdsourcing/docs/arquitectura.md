# Documentación de Arquitectura: Proyecto Crowdsourcing

Este documento describe de manera formal la arquitectura técnica, el flujo sistémico de datos y los principales módulos del proyecto de Crowdsourcing. El diseño se ha establecido en piezas modulares para ser altamente escalable, eficiente, y fácil de mantener para cualquier desarrollador de software o analista que se disponga a administrar el entorno tecnológico.

---

## 1. Visión General de la Arquitectura

El ecosistema actual del software funciona mediante tres grandes capas de procesamiento:
1. **Capa de Ingesta y Procesamiento de Datos (ETL):** Localiza el origen crudo, lo filtra y garantiza la calidad de ingestión a la base de datos de producción.
2. **Capa del Modelo Predictivo (IA/ML):** Emplea computación estadística inferencial bajo algoritmos de series temporales sobre los registros históricos de base de datos.
3. **Capa de Presentación Web (Frontend):** Entrega tableros analíticos mediante gráficos renderizados con seguridad para usuarios validados.

### Flujo Lógico de los Datos

1. `Descarga externa (Medux a formato .gz)` -> 2. `Procesamiento Local por Lotes (Pandas DataFrame)` -> 3. `Carga en Tablas PostgreSQL (Medux_X)`.
4. `Consulta Data Histórica (Querys SQL)` -> 5. `Validación Cruzada de ML (sktime/Prophet)` -> 6. `Escritura en Base de Datos de Predicciones a 90 días`.
7. `Autenticación Segura de Usuario (LDAP/Streamlit Authenticator)` -> 8. `Dashboard Visual (Streamlit Mapas y Dashboards)` -> 9. `Consumo del Analista`.

---

## 2. Descripción de Componentes Internos

### 2.1 Módulo de Extracción y Transformación (Pipeline ETL)
Dirigido principalmente por scripts autónomos como `medux_to_db.py` y `medux_x_to_db.py`. Estas rutinas actúan como conductos confiables de datos:
- **Descarga y Extracción:** Automatizan el proceso de requerir volúmenes transaccionales (Big Data) pesados desde servidores remotos por FTP o APIs simuladas hacia un almacenamiento en `/datasets`.
- **Pre-procesamiento (Limpieza de Datos):** Basado en la potente librería analítica `pandas`. Se encarga de descartar columnas vacías, estandarizar tipos (Float/Int), ajustar variables *DateTime* a la zona horaria *America/Bogota* y aislar la muestra exclusivamente correspondiente a los proveedores target (p.ej.: *Movistar Colombia*).
- **Carga en PostgreSQL (Load):** Genera inserciones de alta eficiencia enviando *chunks* predeterminados por el módulo subyacente interactuando con el framework `SQLAlchemy` e implementaciones locales en `database.py`.

### 2.2 Módulo de Machine Learning Avanzado (Modelo Prophet)
A cargo primordialmente del script `prediction_script.py` asistido por algoritmos en `/prediction_model`.
- **Propósito:** Anticipar desviaciones métricas en el rendimiento de red agrupado a nivel de municipio y localidad.
- **Implementación Analítica:** A través de librerías avanzadas se insta a un **Prophet Model** entrenado asincrónicamente con la profundidad de los informes guardados en la base de datos (Ej: un margen de aprendizaje de los últimos 12 meses). 
- **Salida de Resultados:** Emite un vector de pronóstico extendido a **90 días adelante**. Del proceso se derivan métricas para verificar fiabilidad con el margen de error precalculado del algoritmo validado en (CV Mean Absolute Error - MAE, Mean Squared Error - MSE y SMAPE). Las estimaciones resultantes se vacian de nuevo a PostgreSQL mediante inyección SQL sobre las tablas `medux_x.prediction`, `medux_x.regulatory_prediction` y `medux_x.error_metrics` sirviendo de fuente para todo análisis visual a posteriori.

### 2.3 Módulo Frontend o Tablero Interactivo
Orquestado en el archivo base `streamlit_app.py` integrando la agilidad del ecosistema web **Streamlit**.
- **Autenticación en Directorio Activo (LDAP):** Emplea variables seguras guardadas en archivos tipo `secrets` y componentes de autenticación criptográfica (`streamlit-ldap-authenticator`) para asegurar que solo credenciales legítimas emitidas por la empresa pueden desencadenar la generación visual.
- **Gráficos Reactivos React-Streamlit:** En vez de levantar complejas APIs para conectar un motor de Backend a un Frontend estándar (Angular, HTML nativo), Streamlit transforma los componentes Python del paquete de interfaces directamente dentro de la carpeta iterativa `/pages` proveyendo alta escalabilidad para crear más vistas.

### 2.4 Programación y Orquestación de Integraciones
El ciclo no es de carácter reactivo sino completamente automatizado. 
En el nivel superior del repositorio existen *Batch scripts* de entorno local (`.bat` como `medux_x_to_db.bat`, `prediction_script.bat`). 
Estas son secuencias de comandos pre-programadas que se ligan directamente a un orquestador del Sistema Operativo Windows, como su componente de **Programador de Tareas** (Task Scheduler). 
Esto asegura que las inyecciones pesadas sucedan durante horas con menor pico de concurrencia y se procesen de forma transparente sin intervención para los analistas, al tiempo que almacenan rastreos en distintos archivos locales en un directorio `/logs`.
