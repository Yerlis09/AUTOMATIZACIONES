from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
import streamlit as st

from prediction_model.coordinate_logic_visualizer import sktime_forecast_with_cv
from prediction_model.models.prophet_model import create_prophet_model
from prediction_model.operations import (
    calculo_cumplimiento,
    merge_dataframes_on_common_columns,
)

from utils.decrypt import decrypt
import database as db
import logging


engine = create_engine(
    f'postgresql://{decrypt(st.secrets.db_credentials_interferencias.DB_USER)}:{decrypt(st.secrets.db_credentials_interferencias.DB_PASSWORD)}@{st.secrets.db_credentials_interferencias.HOST}:{st.secrets.db_credentials_interferencias.PORT}/{st.secrets.db_credentials_interferencias.DATABASE}')


month_names = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
    ]

ambitos = [
    'Municipal', 'Localidad', 'Resto de departamento', 'Resto de municipio'
    ]

ambit_keys = [
    'dpto_code', 'dpto_name', 'dpto_mpio_code', 'mpio_name', 'locd_code', 'locd_name', 'scope', 'subscope'
    ]

kpi_options = [
    'avg_downloadspeed', 'avg_uploadspeed', 'avg_ping', 'avg_jitter', 'avg_packetloss'
    ]

ambit_columns = [
    'dpto_code',  'dpto_name', 'dpto_mpio_code', 'mpio_name', 'locd_code', 'locd_name', 'scope', 'subscope'
    ]

all_columns = ambit_columns + kpi_options

month_names = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
    ]

kpi_to_column = {
    'avg_downloadspeed': 'avg_pre_downloadspeed',
    'avg_uploadspeed': 'avg_pre_uploadspeed',
    'avg_ping': 'avg_pre_ping',
    'avg_jitter': 'avg_pre_jitter',
    'avg_packetloss': 'avg_pre_packetloss'
}

forecaster = create_prophet_model()
predictions_made = []
HORIZON = 90
maxdate = datetime.now()

final_dataframe_predictions = pd.DataFrame(columns=['date'])
final_dataframe_regulatory = pd.DataFrame()
predictions = pd.DataFrame(columns=['date'])
ambits = pd.DataFrame()

db_final_dataframe_predictions = pd.DataFrame(columns=['date'])
db_final_dataframe_regulatory = pd.DataFrame()
db_final_dataframe_outdated_record_dates = pd.DataFrame()

simple_mae_ambit = pd.DataFrame(columns=all_columns)
cv_mae_ambit = pd.DataFrame(columns=all_columns)
cv_mse_ambit = pd.DataFrame(columns=all_columns)
cv_rmse_ambit = pd.DataFrame(columns=all_columns)
cv_smape_ambit = pd.DataFrame(columns=all_columns)
cv_coverage_ambit = pd.DataFrame(columns=all_columns)

simple_mae_dataframe = pd.DataFrame(columns=all_columns)
cv_mae_dataframe = pd.DataFrame(columns=all_columns)
cv_mse_dataframe = pd.DataFrame(columns=all_columns)
cv_rmse_dataframe = pd.DataFrame(columns=all_columns)
cv_smape_dataframe = pd.DataFrame(columns=all_columns)
cv_coverage_dataframe = pd.DataFrame(columns=all_columns)

simple_mae = 500
cv_mse = 500
cv_rmse = 500
cv_smape = 500
cv_coverage = 500


def replace_string_none_with_null(df):
    return df.applymap(lambda x: np.nan if isinstance(x, str) and x.lower() == 'none' else x)


def is_last_day_month(date):
    date = pd.to_datetime(date, errors='raise')
    next_day = date + pd.Timedelta(days=1)
    return next_day.month != date.month


def extract_ambit_name(tipo_ambito, row):
    """Extrae el nombre del ámbito según el tipo."""
    if tipo_ambito == 'Municipal':
        return f"{row['mpio_name']} - {row['dpto_name']}"
    elif tipo_ambito == 'Localidad':
        return row['locd_code']
    elif tipo_ambito == 'Resto de departamento':
        return row['dpto_name']
    elif tipo_ambito == 'Resto de municipio':
        return row['mpio_name']


def get_quarter_summary_by_ambit(tipo_ambito, ambit_name, last_date):
    db_quarter_summary = db.get_quarter_summary(tipo_ambito, ambit_name, last_date)
    return db_quarter_summary


def apply_weights_to_kpis(df_quarter):
    kpi_columns = [
        'samples_dl_percentil', 'samples_ul_percentil', 'samples_pg_percentil',
        'samples_jt_percentil', 'samples_pl_percentil'
    ]
    for column in kpi_columns:
        df_quarter[f'{column}_weight'] = df_quarter[column] / df_quarter[column].sum()


def get_recursive_dataframes(df_copy):
    cols_downloadspeed = ['date', 'samples_dl', 'samples_dl_percentil', 'avg_downloadspeed']
    cols_uploadspeed = ['date', 'samples_ul', 'samples_ul_percentil', 'avg_uploadspeed']
    cols_ping = ['date', 'samples_pg', 'samples_pg_percentil', 'avg_ping']
    cols_jitter = ['date', 'samples_jt', 'samples_jt_percentil', 'avg_jitter']
    cols_packetloss = ['date', 'samples_pl', 'samples_pl_percentil', 'avg_packetloss']
    return [
        df_copy[cols_downloadspeed], df_copy[cols_uploadspeed], 
        df_copy[cols_ping], df_copy[cols_jitter], df_copy[cols_packetloss]
    ]


def obtener_fecha_mas_reciente(df):
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    return df['date'].max()


def calculate_dates(df_summary_acotado):
    last_date = df_summary_acotado['date'].max()
    last_day = last_date.day
    last_month_name = last_date.strftime("%B")
    last_year = last_date.year
    if last_date.month - 2 == -1:
        month_ini = 11
        year_ini = last_year -1 
    elif last_date.month - 2 == 0:
        month_ini = 12
        year_ini = last_year -1 
    else:
        month_ini = last_date.month - 2
        year_ini = last_year
    date_ini = f"{year_ini}-{month_ini:02d}-{last_day:02d}"
    return last_date, date_ini


def update_dataframes(calculo, row, final_dataframe_regulatory, final_dataframe_predictions, predictions):
    ambit_info = pd.DataFrame([row.values.flatten()], columns=row.index)
    ambit_info = ambit_info.drop(columns=['ambito'])
    duplicated_ambit_info = pd.concat([ambit_info] * len(calculo), ignore_index=True)
    if not predictions.empty:
        ambit_info_repeated = pd.concat([ambit_info] * len(predictions), ignore_index=True)
        if not duplicated_ambit_info.empty:
            res_cal = pd.concat([duplicated_ambit_info, calculo], axis=1)
            cols_cal = ['date'] + [col for col in res_cal.columns if col != 'date']
            res_cal = res_cal[cols_cal]
            final_dataframe_regulatory = merge_dataframes_on_common_columns(final_dataframe_regulatory, res_cal)
            res_pred = pd.concat([ambit_info_repeated, predictions], axis=1)
            cols_pred = ['date'] + list(ambit_info.columns) + [col for col in res_pred.columns if col not in ['date'] + list(ambit_info.columns)]
            res_pred = res_pred[cols_pred]
            final_dataframe_predictions = merge_dataframes_on_common_columns(final_dataframe_predictions, res_pred)
    predictions = pd.DataFrame(columns=['date'])
    return final_dataframe_regulatory, final_dataframe_predictions


def start_prediction(dataset, p_dataframe):
    global predictions, predictions_made, db_final_dataframe_predictions
    global simple_mae, cv_mse, cv_rmse, cv_smape, cv_coverage
    global simple_mae_ambit, cv_mae_ambit, cv_mse_ambit, cv_rmse_ambit, cv_smape_ambit, cv_coverage_ambit
    global simple_mae_dataframe, cv_mae_dataframe, cv_mse_dataframe, cv_rmse_dataframe, cv_smape_dataframe, cv_coverage_dataframe

    if maxdate == obtener_fecha_mas_reciente(dataset):
        predictions_made = []
        df = dataset.copy()
        for kpi in kpi_options:
            df.rename(columns={'date': 'ds', kpi: 'y'}, inplace=True)
            print("Making a prediction.")
            prediction_dictionary = sktime_forecast_with_cv(
                    dataset=df.copy(), 
                    horizon=90, 
                    forecaster=forecaster, 
                    selected_kpi=kpi, 
                    simple_validation=False, 
                    cross_validation=True, 
                    return_prediction=True
                )
            cv_mae = prediction_dictionary['cv_mae']
            cv_mse = prediction_dictionary['cv_mse']
            cv_rmse = prediction_dictionary['cv_rmse']
            cv_smape = prediction_dictionary['cv_smape']
            cv_coverage = prediction_dictionary['cv_coverage']
            prediction_result = prediction_dictionary['prediction'][['ds', 'yhat']]

            cv_mae_ambit[kpi] = cv_mae
            cv_mse_ambit[kpi] = cv_mse
            cv_rmse_ambit[kpi] = cv_rmse
            cv_smape_ambit[kpi] = cv_smape
            cv_coverage_ambit[kpi] = cv_coverage
            
            predictions_made.append(prediction_result)
            if kpi in kpi_to_column:
                column_name = kpi_to_column[kpi]
                prediction_result = prediction_result.rename(columns={'ds': 'date', 'yhat': column_name})
                if column_name in p_dataframe.columns:
                    p_dataframe = p_dataframe.drop(columns=[column_name])
                p_dataframe = pd.merge(
                    p_dataframe, 
                    prediction_result, 
                    on='date', 
                    how='outer'
                )
            df.rename(columns={'ds': 'date', 'y': kpi}, inplace=True)

        if not any(df.empty for df in predictions_made):
            predictions = p_dataframe
            column_values = df[ambit_keys].iloc[0]
            df_columns_to_add = pd.DataFrame([column_values] * len(predictions), columns=ambit_keys).reset_index(drop=True)
            predictions = predictions.reset_index(drop=True)
            predictions = pd.concat([predictions[['date']], df_columns_to_add, predictions.drop(columns=['date'])], axis=1)        
            predictions['date'] = predictions['date'].dt.strftime('%Y-%m-%d')
            db_final_dataframe_predictions = pd.concat([db_final_dataframe_predictions, predictions], ignore_index=True)

            cv_mae_dataframe = pd.concat([cv_mae_dataframe, cv_mae_ambit], ignore_index=True)
            cv_mse_dataframe = pd.concat([cv_mse_dataframe, cv_mse_ambit], ignore_index=True)
            cv_rmse_dataframe = pd.concat([cv_rmse_dataframe, cv_rmse_ambit], ignore_index=True)
            cv_smape_dataframe = pd.concat([cv_smape_dataframe, cv_smape_ambit], ignore_index=True)
            cv_coverage_dataframe = pd.concat([cv_coverage_dataframe, cv_coverage_ambit], ignore_index=True)


def calculate_weighted_averages_and_pct_changes(df_quarter, df_regulatory):
    kpi_columns = ['samples_dl_percentil', 'samples_ul_percentil',
                'samples_pg_percentil', 'samples_jt_percentil', 'samples_pl_percentil']
    for column in kpi_columns:
        new_column_name = f'{column}_weight'
        df_quarter[new_column_name] = df_quarter[column] / df_quarter[column].sum()
    df_quarter['avg_dl_weighted'] = df_quarter['samples_dl_percentil_weight'] * df_quarter['avg_downloadspeed']
    df_quarter['avg_ul_weighted'] = df_quarter['samples_ul_percentil_weight'] * df_quarter['avg_uploadspeed']
    df_quarter['avg_pg_weighted'] = df_quarter['samples_pg_percentil_weight'] * df_quarter['avg_ping']
    df_quarter['avg_jt_weighted'] = df_quarter['samples_jt_percentil_weight'] * df_quarter['avg_jitter']
    df_quarter['avg_pl_weighted'] = df_quarter['samples_pl_percentil_weight'] * df_quarter['avg_packetloss']   
    dl_quarter_value = df_quarter.avg_dl_weighted.sum()
    ul_quarter_value = df_quarter.avg_ul_weighted.sum()
    pg_quarter_value = df_quarter.avg_pg_weighted.sum()
    jt_quarter_value = df_quarter.avg_jt_weighted.sum()
    pl_quarter_value = df_quarter.avg_pl_weighted.sum()
    df_compliance = pd.DataFrame([[
        df_quarter['date'].iloc[-1],  
        dl_quarter_value,
        ul_quarter_value,
        pg_quarter_value,
        jt_quarter_value,
        pl_quarter_value
    ]], columns=['date', 'avg_downloadspeed', 'avg_uploadspeed', 'avg_ping', 'avg_jitter', 'avg_packetloss'])
    df_stats = df_quarter[['date', 'avg_downloadspeed', 'avg_uploadspeed',
                        'avg_ping', 'avg_jitter', 'avg_packetloss']].copy()    
    df_stats = df_stats.iloc[[-1], :] 
    df_pred_pct = pd.concat([df_regulatory.iloc[:, [0]], df_regulatory.iloc[:, -5:]], axis=1)
    df_stats.columns = range(df_stats.shape[1])
    df_compliance.columns = range(df_compliance.shape[1])
    df_pred_pct.columns = range(df_pred_pct.shape[1])
    df_combined = pd.concat([df_compliance, df_pred_pct], ignore_index=True)
    df_changes = df_combined.iloc[:, 1:].pct_change().iloc[1:] * 100
    df_changes.insert(0, 0, df_pred_pct.iloc[:, 0].values)
    df_changes.columns = ['date', 'pct_change_downloadspeed', 'pct_change_uploadspeed', 'pct_change_ping', 'pct_change_jitter', 'pct_change_packetloss']
    return df_changes


def process_ambit(ta, ambts, fd, fdp, ps):
    global db_final_dataframe_regulatory, db_final_dataframe_outdated_record_dates
    global maxdate
    global simple_mae_ambit, cv_mae_ambit, cv_mse_ambit, cv_rmse_ambit, cv_smape_ambit, cv_coverage_ambit
    global simple_mae_dataframe, cv_mae_dataframe, cv_mse_dataframe, cv_rmse_dataframe, cv_smape_dataframe, cv_coverage_dataframe 
    global start_dataset_month
    tipo_ambito = ta
    ambits = ambts.copy()
    final_dataframe_regulatory = fd.copy() 
    final_dataframe_predictions = fdp.copy()
    predictions = ps.copy()
    df_ambit = db.get_ambit_filter_list_model(tipo_ambito)
    if df_ambit.empty:
        logging.INFO(f"No hay datos para el ambito '{tipo_ambito}'")
        return ambits, final_dataframe_regulatory, final_dataframe_predictions, predictions
    else:
        df_ambit.insert(0, 'ambito', tipo_ambito)
        ambits = merge_dataframes_on_common_columns(ambits, df_ambit)
        for index, row in df_ambit.iterrows():
            ambit_name = extract_ambit_name(tipo_ambito, row)
            df_summary_acotado = db.get_ambit_summary_model(tipo_ambito, ambit_name, start_dataset_month)
            logging.info(f"{index}: {tipo_ambito}, {ambit_name}")
            if df_summary_acotado.empty: 
                logging.info(f"df_summary_acotado esta vacio.") 
            else:
                last_recorded_date = obtener_fecha_mas_reciente(df_summary_acotado)
                dias_atraso = (maxdate - last_recorded_date).days
                if maxdate >= last_recorded_date:
                    if maxdate == last_recorded_date: 
                        logging.info(f"La fecha mas reciente del ambito coincide con la fecha actual.")
                    if maxdate > last_recorded_date:
                        logging.info(f"La fecha mas reciente del ambito esta atrasada con respecto a la fecha actual por {dias_atraso} dias.") 
                    if dias_atraso > 30:
                        logging.info(f"No se realizara la prediccion.") 
                        row_dict = row.to_dict()
                        df_row = pd.DataFrame([row_dict])
                        df_row = df_row.drop('ambito', axis=1)
                        df_row['last_recorded_date'] = last_recorded_date.date()
                        db_final_dataframe_outdated_record_dates = pd.concat([db_final_dataframe_outdated_record_dates, df_row], ignore_index=True)  
                    else:
                        logging.info(f"Se realizara la prediccion.") 
                        maxdate = last_recorded_date 
                        cv_mae_ambit = pd.DataFrame(columns=all_columns)
                        cv_mse_ambit = pd.DataFrame(columns=all_columns)
                        cv_rmse_ambit = pd.DataFrame(columns=all_columns)
                        cv_smape_ambit = pd.DataFrame(columns=all_columns)
                        cv_coverage_ambit = pd.DataFrame(columns=all_columns)
                        row_dict = row.to_dict()
                        df_row = pd.DataFrame([row_dict])
                        df_row = df_row.drop('ambito', axis=1)

                        cv_mae_ambit.loc[index, df_row.columns] = df_row.iloc[0]
                        cv_mse_ambit.loc[index, df_row.columns] = df_row.iloc[0]
                        cv_rmse_ambit.loc[index, df_row.columns] = df_row.iloc[0]
                        cv_smape_ambit.loc[index, df_row.columns] = df_row.iloc[0]
                        cv_coverage_ambit.loc[index, df_row.columns] = df_row.iloc[0]

                        last_date, date_ini = calculate_dates(df_summary_acotado)
                        df_quarter = get_quarter_summary_by_ambit(tipo_ambito, ambit_name, date_ini)
                        apply_weights_to_kpis(df_quarter)
                        start_prediction(df_summary_acotado, predictions)
                        if not any(df.empty for df in predictions_made):
                            calculo = calculo_cumplimiento(
                                get_recursive_dataframes(df_quarter).copy(), 
                                predictions_made.copy(), 
                                kpi_options, 
                            )
                            column_values = df_quarter[ambit_keys].iloc[0]
                            df_columns_to_add = pd.DataFrame([column_values] * len(calculo), columns=ambit_keys).reset_index(drop=True)
                            calculo = calculo.reset_index(drop=True)
                            calculo = pd.concat([calculo[['date']], df_columns_to_add, calculo.drop(columns=['date'])], axis=1)        
                            if not is_last_day_month(calculo['date'].iloc[-1]):
                                calculo = calculo[:-1]
                            
                            df_predict_months = db.get_predict_months()

                            if df_predict_months.empty:
                                logging.warning("⚠️ La tabla regulatory_prediction no contiene fechas. Se usará una fecha por defecto para continuar.")
                                oldest_date = datetime.now() - relativedelta(months=1)
                            else:
                                my_months = pd.to_datetime(df_predict_months['date'].unique())
                                oldest_date = min(my_months)
                            
                            older_month = (oldest_date - relativedelta(months=1)).strftime('%Y-%m')
                            older_month_dt = datetime.strptime(older_month, '%Y-%m')
                            first_older_month = (older_month_dt - relativedelta(months=2)).strftime('%Y-%m')
                            date_ini = f"{first_older_month}-01"

                            df_changes = calculate_weighted_averages_and_pct_changes(df_quarter, calculo)
                            calculo = calculo.merge(df_changes, on='date')
                            db_final_dataframe_regulatory = pd.concat([db_final_dataframe_regulatory, calculo], ignore_index=True)
                            if not calculo.empty:
                                logging.info(f"Calculo realizado correctamente!")
                                final_dataframe_regulatory, final_dataframe_predictions = update_dataframes(
                                    calculo, row, final_dataframe_regulatory, final_dataframe_predictions, predictions
                                )
                else:
                    logging.info("La fecha máxima del ámbito excede la fecha de hoy. Revisar la base de datos.")
                maxdate = datetime.now()
        return ambits, final_dataframe_regulatory, final_dataframe_predictions, predictions


def process_error_df(cv_mae_dataframe, cv_mse_dataframe, 
                        cv_rmse_dataframe, cv_smape_dataframe, 
                        cv_coverage_dataframe):
    dataframes = [
        ("MAE", cv_mae_dataframe),
        ("MSE", cv_mse_dataframe),
        ("RMSE", cv_rmse_dataframe),
        ("SMAPE", cv_smape_dataframe),
        ("COVERAGE", cv_coverage_dataframe)
    ]
    
    processed_dfs = []
    for metric_name, df in dataframes:
        df_copy = df.copy()
        df_copy.insert(0, 'metric', metric_name)
        processed_dfs.append(df_copy)
    final_errors_dataframe = pd.concat(processed_dfs, ignore_index=True)
    
    return final_errors_dataframe


if __name__ == "__main__":
    logging.basicConfig(
        filename='prediction_crowdsourcing.log',  
        filemode="w",
        level=logging.INFO, 
        format='%(asctime)s - %(levelname)s - %(message)s'
        )
    for name in logging.Logger.manager.loggerDict.keys():
        if name in ('prophet', 'fbprophet', 'cmdstanpy'):  
            logging.getLogger(name).setLevel(logging.WARNING)

    with engine.connect() as conn:
        latest_date = pd.read_sql_query("SELECT MAX(date) AS max_date FROM medux_x.ambit_summary", conn)['max_date'][0]
    start_dataset_month = (latest_date - relativedelta(months=12)).replace(day=1)
    start_dataset_month = start_dataset_month.strftime("%Y-%m-%d")

    summary_max_date = db.get_max_date('medux_x.ambit_summary')
    summary_max_date = datetime.strptime(
        summary_max_date, '%Y-%m-%d') + timedelta(days=1)
    summary_max_date = summary_max_date.strftime('%Y-%m-%d')

    with engine.connect() as conn:
        result = conn.execute(text('SELECT MIN(date) from medux_x.prediction;'))
        prediction_min_date = result.fetchone()[0]

    logging.info(f"Fecha de hoy : {maxdate}.")
    logging.info(f"Fecha mas reciente en ambit_summary : {summary_max_date}.")
    logging.info(f"Fecha mas antigua en las predicciones : {prediction_min_date}.")
    logging.info(f"Fecha inicial del dataset : {start_dataset_month}.")
    if True:#summary_max_date > prediction_min_date:
        logging.info(f"Datos nuevos encontrados, iniciando predicciones.")
        for tipo_ambito in ambitos:
            print("tipo_ambito : "+tipo_ambito)
            ambits, final_dataframe_regulatory, final_dataframe_predictions, predictions = process_ambit(tipo_ambito, ambits, final_dataframe_regulatory.copy(), final_dataframe_predictions.copy(), predictions.copy())
            
        db_final_dataframe_error = process_error_df(cv_mae_dataframe, cv_mse_dataframe, 
                               cv_rmse_dataframe, cv_smape_dataframe, 
                               cv_coverage_dataframe)

        db_final_dataframe_error["dpto_code"] = db_final_dataframe_error["dpto_code"].apply(pd.to_numeric, errors='coerce')
        db_final_dataframe_error["dpto_mpio_code"] = db_final_dataframe_error["dpto_mpio_code"].apply(pd.to_numeric, errors='coerce')
        db_final_dataframe_error["locd_code"] = db_final_dataframe_error["locd_code"].apply(pd.to_numeric, errors='coerce')

        db_final_dataframe_predictions.to_sql(name="prediction", schema='medux_x', con=engine, if_exists='replace', index=False)
        db_final_dataframe_regulatory.to_sql(name="regulatory_prediction", schema='medux_x', con=engine, if_exists='replace', index=False)
        db_final_dataframe_error.to_sql(name="error_metrics", schema='medux_x', con=engine, if_exists='replace', index=False)
        db_final_dataframe_outdated_record_dates.to_sql(name="outdated_ambits", schema='medux_x', con=engine, if_exists='replace', index=False)
    else:
        logging.info(f"La informacion de las predicciones ya se encuentra actualizada. Se detendra la ejecucion.")