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
cd /d "F:\Dashboard CAB"
waitress-serve --host 0.0.0.0 --port 8050 app_mantenimiento:server
ECHO ============================
ECHO End
ECHO ============================