import streamlit as st
import pandas as pd
from sklearn.metrics import mean_absolute_error
from prophet.diagnostics import cross_validation, performance_metrics
import pandas as pd

global_pred_results = None

def preprocess_data(dataset, selected_kpi, frequency="D"):
    if 'ds' not in dataset.columns:
        print("La columna 'ds' (fecha) no se encuentra en el DataFrame.")

    if not pd.api.types.is_datetime64_any_dtype(dataset['ds']):
        dataset['ds'] = pd.to_datetime(dataset['ds'])

    dataset.set_index('ds', inplace=True)
    dataset = dataset.resample(rule=frequency).sum().interpolate(method="time").reset_index()
    
    dataset.rename(columns={dataset.columns[0]: 'ds', selected_kpi: 'y'}, inplace=True)

    return dataset


def predict_future(forecaster, dataset, horizon, frequency):
    global global_pred_results
    
    last_date = dataset['ds'].max()
    future_dates = pd.date_range(start=last_date, periods=horizon + 1, freq=frequency)[1:]
    future = pd.DataFrame({'ds': future_dates})
    global_pred_results = forecaster.predict(future)    
    return global_pred_results

def get_simple_validation(forecaster, dataset, horizon):
    split_index = int(len(dataset) * 0.8)
    y_train, y_test = dataset[:split_index], dataset[split_index:]
    future = pd.DataFrame({'ds': y_test['ds']})
    y_pred = forecaster.predict(future)
    mae = mean_absolute_error(y_test['y'], y_pred['yhat'])
    return y_train, y_test, y_pred, mae

def get_cross_validation(forecaster, horizon):
    initial_window = '30 days'
    period = f'{horizon // 2} days'
    df_cv = cross_validation(forecaster, initial=initial_window, period=period, horizon=f'{horizon} days')
    df_p = performance_metrics(df_cv)
    return df_cv, df_p

def get_prediction_table():
    global global_pred_results
    
    if global_pred_results is None:
        raise ValueError("No hay datos de predicción disponibles. Realiza una predicción primero.")
    return global_pred_results[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
