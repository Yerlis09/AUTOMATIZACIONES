@ECHO OFF 
TITLE Execute python script on virtual environment
ECHO Please Wait...
:: Section 1: Activate the environment.
ECHO ============================
ECHO Activate
ECHO ============================
@CALL "F:\Crowdsourcing\.venv\Scripts\activate.bat" venv
:: Section 2: Execute python script.
ECHO ============================
ECHO Executing application
ECHO ============================
cd /d F:\Crowdsourcing
F:\Crowdsourcing\.venv\Scripts\streamlit run streamlit_app.py > NUL
ECHO ============================
ECHO End
ECHO ============================