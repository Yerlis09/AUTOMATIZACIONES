from prophet import Prophet

def create_prophet_model():
    prophet_model = Prophet(
    seasonality_prior_scale=100,
    changepoint_prior_scale=0.05, 
    n_changepoints=300,
    seasonality_mode='multiplicative',
    yearly_seasonality=False,
    weekly_seasonality=True, 
    daily_seasonality=True
    )
    prophet_model.add_seasonality(
        name='monthly', 
        period=30.5,
        fourier_order=10,
        prior_scale=0.1,
        mode='additive',
    )
    return prophet_model