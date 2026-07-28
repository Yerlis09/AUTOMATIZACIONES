import os
import datetime
import pandas as pd
import utils.database as db
import utils.python_email as email
import json
import logging

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

log_filename = "log_send_email.log" 
logging.basicConfig(
    filename=os.path.join(LOG_DIR, log_filename),
    filemode="w",  
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

SUCCESS_FLAG_FILE = "medux_status.json"

try:
    if True:  # os.path.exists(SUCCESS_FLAG_FILE):
        # with open(SUCCESS_FLAG_FILE, "r") as f:
        #     status = json.load(f)
        if True:  # status.get("success"):
            logging.info("Medux X completado exitosamente. Iniciando flujo de correo.")
            now = datetime.datetime.now()

            year = now.year
            previous_month = (now.month - 2) % 12 or 12
            year_ini = now.year if now.month > 2 else now.year - 1
            month_ini = previous_month
            date_ini = f"{year_ini}-{month_ini:02d}-01"
            logging.info(f"Fecha inicial para compliance: {date_ini}")

            predict_month = db.get_predict_months().max()
            earlier_predict_month = predict_month['date']

            df_real = db.get_ambit_summary_compliance(date_ini)
            df_pred = db.get_regulatory_prediction(earlier_predict_month)
            logging.info("Comenzando con los sectores:")
            logging.info(email.get_month_year(now))
            df_sectors = db.get_records(email.get_month_year(now))
            logging.info("Done.")

            summary_table_real, excel_data_real, act_date_real = email.get_summary_table_real(df_real)
            summary_table_pred, excel_data_pred, act_date_pred = email.get_summary_table_pred(df_pred, earlier_predict_month)
            summary_table_sectors_0, summary_table_sectors_1, summary_table_sectors_2, summary_table_sectors_3, summary_table_sectors_4, summary_table_sectors_5, excel_data_sectors, act_date_sectors = email.get_summary_table_sectors(df_sectors, now)

            logging.info("Summaries.")

            html_table_real = summary_table_real.to_html(index=False, classes='styled-table', border=0, header=True)
            html_table_pred = summary_table_pred.to_html(index=False, classes='styled-table', border=0, header=True)
            html_table_sectors_0 = summary_table_sectors_0.to_html(index=False, classes='styled-table', border=0, header=True) 
            html_table_sectors_1 = summary_table_sectors_1.to_html(index=False, classes='styled-table', border=0, header=True) 
            html_table_sectors_2 = summary_table_sectors_2.to_html(index=False, classes='styled-table', border=0, header=True) 
            html_table_sectors_3 = summary_table_sectors_3.to_html(index=False, classes='styled-table', border=0, header=True) 
            html_table_sectors_4 = summary_table_sectors_4.to_html(index=False, classes='styled-table', border=0, header=True) 
            html_table_sectors_5 = summary_table_sectors_5.to_html(index=False, classes='styled-table', border=0, header=True) 
            print(html_table_sectors_0)
            logging.info("Tablas HTML.")   
            
            email.send_email(html_table_real, excel_data_real, act_date_real, 
                            html_table_pred, excel_data_pred, act_date_pred,
                            html_table_sectors_0, html_table_sectors_1, html_table_sectors_2,
                            html_table_sectors_3, html_table_sectors_4, html_table_sectors_5,
                            excel_data_sectors, act_date_sectors)
            logging.info("Correo enviado exitosamente.")
            # os.remove(SUCCESS_FLAG_FILE)
        else:
            logging.warning("Medux X no se ejecutó correctamente. No se enviará el correo.")
    else:
        logging.warning("El archivo de estado no existe. No se enviarán correos.")
except Exception as e:
    logging.exception(f"Error inesperado durante la ejecución del script: {e}")
