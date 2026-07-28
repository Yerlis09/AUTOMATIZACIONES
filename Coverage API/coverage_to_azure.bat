@ECHO OFF 
TITLE Execute python script on virtual environment
ECHO Please Wait...
:: Section 1: Activate the environment.
ECHO ============================
ECHO Activate
ECHO ============================
@CALL "F:\Coverage API\.venv\Scripts\activate.bat" venv
:: Section 2: Execute python script.
ECHO ============================
ECHO coverage_to_db_azure.py
ECHO ============================
python "F:\Coverage API\coverage_to_db_azure.py"

ECHO ============================
ECHO End
ECHO ============================
PAUSE