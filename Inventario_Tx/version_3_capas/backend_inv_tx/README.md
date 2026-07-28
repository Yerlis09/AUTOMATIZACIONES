# Script Conciliación Datos Gestores vs Máximo TX

## Descripción
Este proyecto es un script diseñado para automatizar el proceso de conciliación de los elementos HL5 que se encuentran tanto en los gestores (HUAWEI y NOKIA) como en el Inventario Máximo, asegurando la integridad y consistencia de la información entre ambas partes. El script realiza la verificación y actualización de datos en Maximo, basándose en los reportes de los gestores de red.

## Características
- Automatización del proceso de conciliación.
- Validación de datos entre gestores TX y Máximo.
- Generación de reportes con los resultados de la conciliación.

## Carpetas y archivos principales:
    main.py: archivo principal que realiza todo el proceso de automatización
    exec.bat: archivo batch script para la configuración del entorno virtual de Python, instalación de dependencias y la ejecución del main.py
    logs.log: archivo para la escritura de logs de ejecución del script
    data/: carpeta donde se ubican los insumos que usa el script
    historico_insumos/: carpeta que contiene todos los insumos que ya fueron conciliados
    output/: carpeta donde se ubican el reportes generado
    historico_output/: carpeta a donde se moverá el reporte despues de haberse enviado
    src/: carpeta que contiene toda la logica de negocio

## La automatización utiliza los siguientes archivos de entrada como insumos

- `FUSION_INV.xlsx`  
- `Inventario-Nokia_Fusion_18112024.csv`  
- `NE Report_2024-11-18_16-00-38_0.csv`  

**IMPORTANTE:**  
Los insumos deben tener obligatoriamente la misma nomenclatura en sus nombres y el mismo formato de extensión para que la automatización sea un éxito.

## Salida

La automatización genera el reporte *Análisis_integridad_datos_inventario_HL5(TX).xlsx* en la siguiente ruta:
```plaintext
output/
    Análisis_integridad_datos_inventario_HL5(TX).xlsx

Y mueve los insumos utilizados a la ruta:
```plaintext
historico_insumos/
    FUSION_INV_{fecha_actual}.xlsx
    Inventario-Nokia_Fusion_18112024_{fecha_actual}.xlsx
    NE Report_2024-11-18_16-00-38_0_{fecha_actual}.xlsx

## Tecnologías Utilizadas
- **Lenguaje:** Python
- **Base de datos:** PostgreSQL
- **Principales librerías:** `pandas`, `openpyxl`, `SQLAlchemy`, `psycopg2` 

## Requisitos Previos
1. Python 3.12.7
2. PostgreSQL 17
3. Librerías necesarias instaladas mediante `pip install -r requirements.txt`.
4. Acceso a los datos de los gestores TX y Máximo en formato compatible.

## Instalación
1. Clona este repositorio:
   ```bash
   git clone hhttps://CelulaAIOPSredes@dev.azure.com/CelulaAIOPSredes/generacion-reportes-mintic/_git/script-conciliacion-datos-gestores-tx-vs-maximo
   cd script-conciliacion-datos-gestores-tx-vs-maximo

## Ejecución

Para ejecutar la automatización, seguir los siguientes pasos:

1. Ubicar los 3 archivos(insumo) en la carpeta `data/`.   
3. Ejecutar el archivo `exec.bat`.  
4. Finalizada la ejecución de la automatización y ubica el reporte generado en la carpeta `output/`.  