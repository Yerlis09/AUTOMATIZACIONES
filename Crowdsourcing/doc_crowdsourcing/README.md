# Dashboard de Crowdsourcing y Predicción 📊

## Descripción General
El proyecto **Crowdsourcing** es una plataforma integral diseñada para la extracción, procesamiento, análisis y visualización de datos de calidad de red (velocidad de descarga/carga, latencia, fluctuación, entre otros) provenientes de mediciones de crowdsourcing de usuarios (proveedor Medux).

Además del procesamiento ETL (Extracción, Transformación y Carga), el sistema integra modelos de Inteligencia Artificial basados en series temporales (Prophet) para predecir el comportamiento futuro de los Key Performance Indicators (KPIs) en diferentes ámbitos geográficos.

---

## Componentes Principales

1. **Pipeline de Ingesta (ETL)**: Scripts en Python (`medux_to_db.py`, `medux_x_to_db.py`) responsables de descargar los archivos de datos en formato `.gz`, transformar el conjunto de datos descartando atributos innecesarios, formatear fechas limpias y vaciar la información validada en una base de datos relacional PostgreSQL.
2. **Motor de Predicción (Machine Learning)**: El archivo `prediction_script.py` se encarga de utilizar datos históricos para entrenar y ejecutar un modelo basado en Prophet. Este componente pronostica el comportamiento de la red a 90 días vista (para velocidad, latencia y pérdida de paquetes) y almacena las proyecciones y métricas de error (como MAE, MSE, RMSE) nuevamente en la base de datos para su seguimiento.
3. **Frontend / Dashboard interactivo**: Construido sobre el framework web **Streamlit** (`streamlit_app.py`). Proporciona una interfaz de usuario limpia e interactiva, validada mediante autenticación empresarial LDAP, para presentar de manera modular el despliegue geográfico de calidad del servicio a lo largo de las páginas ubicadas bajo `/pages/`.

---

## Guía de Instalación y Despliegue Local

Para desplegar y ejecutar el entorno de desarrollo local, asegúrese de contar con Python instalado en su máquina y herramientas para manipular entornos virtuales. 
Siga estos pasos desde la consola (*PowerShell, CMD o Terminal*):

1. **Crear un entorno virtual aislado**:
   ```bash
   python -m venv .venv
   ```

2. **Activar el entorno virtual**:
   - En sistemas Windows:
     ```bash
     .venv\Scripts\activate
     ```

3. **Instalar dependencias del proyecto**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar el servidor local de Streamlit**:
   ```bash
   streamlit run streamlit_app.py
   ```

*(Tras la ejecución del último comando automático se abrirá una ventana de navegador apuntando al puerto local `localhost:8501`).*

---

## Documentación de la Arquitectura

Para conocer más integralmente la estructura del producto, la capa de persistencia de datos y la orquestación general de todas las rutinas automáticas programables por `.bat`, por favor consulte la correspondente:
[Documentación de Arquitectura](docs/arquitectura.md)

---
*Nota sobre el almacenamiento local: La carpeta `/datasets` se ignora por defecto en los repositorios o se mantiene vacía en copias locales superficiales debido al alto volumen transaccional de los datos en crudo (aproximadamente 20GB de almacenamiento procesados mensualmente).*
