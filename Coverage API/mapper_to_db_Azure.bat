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
ECHO mapper_to_db_Azure.py
ECHO ============================
python "F:\Coverage API\mapper_to_db_Azure.py"

ECHO ============================
ECHO End
ECHO ============================