import streamlit as st
import matplotlib.pyplot as plt
from prophet.plot import plot_cross_validation_metric
import pandas as pd


def display_forecast(dataset, y_pred, horizon):
    dataset['ds'] = pd.to_datetime(dataset['ds'])
    y_pred['ds'] = pd.to_datetime(y_pred['ds'])

    last_date = dataset['ds'].max()

    xlim_start = last_date - pd.DateOffset(days=horizon * 3)
    xlim_end = last_date + pd.DateOffset(days=horizon)

    fig_future = plt.figure(figsize=(12, 6))
    plt.plot(dataset.set_index('ds')['y'].tail(
        horizon * 3), label="Actual", color="black")
    plt.fill_between(y_pred['ds'], y_pred['yhat_lower'], y_pred['yhat_upper'],
                     color="blue", alpha=0.1, label="Intervalo de Confianza")
    plt.plot(y_pred['ds'], y_pred['yhat'], label="Predicción", color="red")
    plt.title(f"Predicción de los siguientes {horizon} días")
    plt.xlabel("Tiempo")
    plt.ylabel("Velocidad de Descarga (MB)")
    plt.legend()
    plt.grid(True)
    plt.xlim(xlim_start, xlim_end)
    st.pyplot(fig_future)


def display_validation_simple(y_train, y_test, y_pred, mae):
    st.write(f"Mean Absolute Error (MAE) en Validación Simple: {mae}")
    st.write("**Validación Simple: Comparación entre predicción y datos reales**")

    y_train['ds'] = pd.to_datetime(y_train['ds'])
    y_test['ds'] = pd.to_datetime(y_test['ds'])
    y_pred['ds'] = pd.to_datetime(y_pred['ds'])

    fig_val_simple = plt.figure(figsize=(12, 6))
    plt.plot(y_train.set_index('ds')['y'], label="Entrenamiento", color="blue")
    plt.plot(y_test.set_index('ds')['y'], label="Prueba", color="black")
    plt.fill_between(y_pred['ds'], y_pred['yhat_lower'], y_pred['yhat_upper'],
                     color="blue", alpha=0.1, label="Intervalo de Confianza")
    plt.plot(y_pred['ds'], y_pred['yhat'], label="Predicción", color="red")
    plt.title("Predicción de Velocidad de Descarga en Aguachica, Cesar")
    plt.xlabel("Fecha")
    plt.ylabel("Velocidad de Descarga (MB)")
    plt.legend()
    plt.grid(True)
    st.pyplot(fig_val_simple)


def display_validation_cross(df_cv, df_p):
    st.write("**Validación Cruzada: Evolución del error a través del tiempo**")

    fig_cv_mape = plot_cross_validation_metric(df_cv, metric='mape')
    plt.title("Comportamiento del MAPE en el tiempo")
    st.pyplot(fig_cv_mape)

    df_p['horizon'] = df_p['horizon'].apply(
        lambda x: x.total_seconds() / (60 * 60 * 24))
    st.write("**Métricas de Validación Cruzada: MAE y MAPE**")
    st.dataframe(df_p[['horizon', 'mape', 'mae']])


def display_prediction_table(y_pred):
    st.write("**Tabla de Predicciones**")
    y_pred['ds'] = pd.to_datetime(y_pred['ds'])
    y_pred = y_pred.sort_values(by='ds').reset_index(drop=True)
    st.dataframe(y_pred[['ds', 'yhat', 'yhat_lower', 'yhat_upper']])
