import pandas as pd
import streamlit as st
from prediction_model.logic import preprocess_data 
from prediction_model.logic import predict_future 
from prediction_model.logic import get_simple_validation 
from prediction_model.logic import get_cross_validation
from prediction_model.visualizer import display_forecast  
from prediction_model.visualizer import display_validation_simple  
from prediction_model.visualizer import display_validation_cross    

def sktime_forecast_with_cv(dataset, horizon, forecaster, selected_kpi, frequency="D", simple_validation=False, cross_validation=False, graphics=False, return_prediction=False):
    res={
        'simple_mae':9999,
        'cv_mae':9999,
        'cv_mse':9999,
        'cv_rmse':9999,
        'cv_smape':9999,
        'cv_coverage':9999,
        'prediction' : pd.DataFrame(columns=['ds', 'yhat'])

    }
    if len(dataset) >= horizon:
        try:
            dataset = preprocess_data(dataset, selected_kpi, frequency)
            if not all(col in dataset.columns for col in ["ds", "y"]):
                raise ValueError("El DataFrame debe tener columnas 'ds' y 'y'.")
            dataset["ds"] = pd.to_datetime(dataset["ds"])
            dataset["y"] = pd.to_numeric(dataset["y"])
        except ValueError as e:
            print(str(e))
            return None
        forecaster = forecaster.__class__()
        forecaster.fit(dataset.dropna())
        y_pred = predict_future(forecaster, dataset, horizon, frequency)
        if simple_validation:
            y_train, y_test, y_pred_val, mae = get_simple_validation(forecaster, dataset, horizon)
            res['simple_mae'] = mae
        if cross_validation:
            try:
                df_cv, df_p = get_cross_validation(forecaster, horizon)
                df_p['horizon'] = df_p['horizon'].dt.days
                res['cv_mae'] = df_p['mae'].mean()
                res['cv_mse'] = df_p['mse'].mean()
                res['cv_rmse'] = df_p['rmse'].mean()
                res['cv_smape'] = df_p['smape'].mean()
                res['cv_coverage'] = df_p['coverage'].mean()
            except (TypeError, ValueError):
                df_cv = pd.DataFrame()
                df_p = pd.DataFrame()
        if graphics:
            display_forecast(dataset, y_pred, horizon)
        if return_prediction:
            res['prediction'] = y_pred             
        return res 
    return res