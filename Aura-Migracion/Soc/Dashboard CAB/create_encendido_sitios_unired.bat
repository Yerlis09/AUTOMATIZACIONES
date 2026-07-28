@ECHO OFF 
TITLE Execute python script on virtual environment
ECHO Please Wait...
:: Section 1: Activate the environment.
@CALL "F:\Dashboard CAB\.venv\Scripts\activate.bat" venv
ECHO ============================
ECHO Virtual Environment Activated
ECHO ============================
:: Section 2: Execute python script.
ECHO ============================
ECHO Executing application
ECHO ============================
python "F:\Dashboard CAB\create_encendido_sitios_unired.py"

ECHO ============================
ECHO End
ECHO ============================