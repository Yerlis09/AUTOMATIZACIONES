@echo off

:: Configuración del entorno virtual
if not exist .venv (
    echo Creando entorno virtual...
    python -m venv .venv || (
        echo Error: No se pudo crear el entorno virtual.
        exit /b 1
    )
)

echo Activando entorno virtual...
call .venv\Scripts\activate.bat || (
    echo Error: No se pudo activar el entorno virtual.
    exit /b 1
)

:: Instalar dependencias
if not exist requirements.txt (
    echo Instalando dependencias...
    pip install -r requirements.txt || (
        echo Error: Falló la instalación de dependencias.
        exit /b 1
    )
) else (
    echo Advertencia: Ya existe el archivo requirements.txt.
)

:: Ejecutar el script principal
if exist main.py (
    echo Ejecutando main.py...
    python main.py || (
        echo Error: Falló la ejecución de main.py.
        exit /b 1
    )
    echo Ejecución completada.
) else (
    echo Error: No se encontró main.py.
    exit /b 1
)
