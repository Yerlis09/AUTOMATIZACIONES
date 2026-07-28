from calendar import monthrange
import pandas as pd

kpi_columns = ['avg_downloadspeed', 'avg_uploadspeed',
               'avg_ping', 'avg_jitter', 'avg_packetloss']


def calculo_cumplimiento(dfl, predictions, kpis):
    df_list = dfl.copy()
    p = predictions.copy()
    if not isinstance(df_list, list) or not df_list:
        print("La lista de DataFrames está vacía o no es una lista.")
        return pd.DataFrame()
    tabla_cumplimiento = []
    res = {}
    for table, prediction, kpi in zip(df_list, p, kpis):
        if table.empty:
            print(
                f"El DataFrame para {kpi} está vacío. No se puede calcular el cumplimiento regulatorio.")
            continue

        tablas_ponderadas = calculo_regulatorio_futuro(table, prediction)

        res[kpi] = tablas_ponderadas
        tabla_cumplimiento.append(res[kpi])

    final = renombrar_columnas(tabla_final(tabla_cumplimiento))
    return final


def calculo_regulatorio_futuro(co, p):
    calculo_original = co.copy()
    predicciones = p.copy()
    done = []
    mid_day = []
    if is_last_day_month(calculo_original):
        done = calculo_original.iloc[:-
                                     1].drop(calculo_original.columns[2], axis=1)
        mid_day = calculo_original.iloc[[-1]
                                        ].drop(calculo_original.columns[2], axis=1)
    else:
        done = calculo_original.iloc[:-
                                     1].drop(calculo_original.columns[2], axis=1)
        mid_day = calculo_original.iloc[[-1]
                                        ].drop(calculo_original.columns[2], axis=1)
    predicciones_con_muestras = agregar_muestras_a_predicciones(
        mid_day, predicciones)

    predicciones_con_muestras.columns = done.columns

    dataframes = [done, mid_day, predicciones_con_muestras]
    muestras = pd.concat(dataframes, ignore_index=True)

    resumen_muestras = resumir_por_mes(muestras)
    calculo_pesos = calcular_pesos(resumen_muestras)
    calculo_ponderado = calcular_ponderado(calculo_pesos)[1]
    return calculo_ponderado


def is_last_day_month(df):
    try:
        df['date'] = pd.to_datetime(df['date'])
        if df.empty:
            print(
                "El dataframe está vacío. No se puede determinar si es el último día del mes.")
            return False
        ultima_fecha = df['date'].iloc[-1]
        ultimo_dia_mes = monthrange(ultima_fecha.year, ultima_fecha.month)[1]
        return ultima_fecha.day == ultimo_dia_mes
    except Exception as e:
        print(f"Ocurrió un error: {e}")
        return False


def agregar_muestras_a_predicciones(df, pred):
    new = pred.copy()
    res = calcular_promedio_muestras_diarias(df)
    new['ds'] = pd.to_datetime(new['ds'])
    new.set_index('ds', inplace=True)
    cantidades_muestras = []
    base_cantidad = res[0]
    promedio_diario = res[1]
    for i in range(len(new)):
        if i == 0:
            cantidad = base_cantidad + promedio_diario
        else:
            mes_actual = new.index[i].month
            mes_anterior = new.index[i - 1].month
            if mes_actual != mes_anterior:
                cantidad = promedio_diario
            else:
                cantidad = cantidades_muestras[-1] + promedio_diario
        cantidades_muestras.append(cantidad)
    new['Cantidad de muestras'] = cantidades_muestras
    new['Cantidad de muestras'] = new['Cantidad de muestras'].round().astype(int)
    new.reset_index(inplace=True)
    cols = list(new.columns)
    cols.insert(len(cols) - 2, cols.pop())
    new = new[cols]
    new.iloc[:, -1] = new.iloc[:, -1].round(3)
    return new


def calcular_promedio_muestras_diarias(df):
    if isinstance(df, list):
        df = pd.DataFrame(df)
    if df.shape[0] != 1:
        raise ValueError("El DataFrame debe tener una sola fila")
    fecha = pd.to_datetime(df.iloc[0, 0])
    dia_del_mes = fecha.day
    cantidad_muestras = df.iloc[0, 1]
    promedio_diario = cantidad_muestras / dia_del_mes
    return [cantidad_muestras, promedio_diario]


def resumir_por_mes(df):
    df.iloc[:, 0] = pd.to_datetime(df.iloc[:, 0])
    df_resumido = df.groupby(pd.to_datetime(df.iloc[:, 0]).dt.to_period('M')).agg({
        df.columns[0]: 'max',
        df.columns[-2]: 'last',
        df.columns[-1]: 'last'
    }).reset_index(drop=True)
    df_resumido.iloc[:, -1] = df_resumido.iloc[:, -1].round(3)
    return df_resumido


def calcular_pesos(df):
    ultima_columna = df.columns[-1]
    peso_kpi = f'peso_{ultima_columna}'
    tablas_ventanas = []
    for i in range(len(df) - 2):
        ventana = df.iloc[i:i+3].copy()
        suma_ventana = ventana.iloc[:, 1].sum()
        ventana[peso_kpi] = ventana.iloc[:, 1] / suma_ventana
        ventana[peso_kpi] = ventana[peso_kpi].round(3)
        tablas_ventanas.append(ventana)
    return tablas_ventanas


def calcular_ponderado(tablas_ventanas):
    suma_anterior = pd.DataFrame()
    for i, df in enumerate(tablas_ventanas):
        penultima_columna = df.columns[-2]
        ponderado_kpi = f'ponderado_{penultima_columna}'
        df[ponderado_kpi] = df.iloc[:, -2] * df.iloc[:, -1]
        df[ponderado_kpi] = df[ponderado_kpi].round(3)
        tabla_actual = actualizar_cumplimiento(df, suma_anterior)
        tabla_actual[ponderado_kpi] = tabla_actual.iloc[:, -3] * \
            tabla_actual.iloc[:, -2]
        tabla_actual[ponderado_kpi] = tabla_actual[ponderado_kpi].round(3)
        df.iloc[:, 2] = tabla_actual.iloc[:, 2]
        df[ponderado_kpi] = tabla_actual.iloc[:, -3] * tabla_actual.iloc[:, -2]
        df[ponderado_kpi] = tabla_actual[ponderado_kpi].round(3)
        tablas_ventanas[i] = df
        suma_anterior = pd.concat(
            [suma_anterior, calcular_suma(df)], ignore_index=True)

    last = len(tablas_ventanas)-1
    tablas_ventanas[last] = actualizar_cumplimiento(df, suma_anterior)
    last_window = tablas_ventanas[last]
    last_window[ponderado_kpi] = last_window.iloc[:, -3] * \
        last_window.iloc[:, -2]
    last_window[ponderado_kpi] = last_window[ponderado_kpi].round(3)

    res = [last_window.copy(), suma_anterior.copy()]
    return res


def actualizar_cumplimiento(df, calculo):
    tabla_grande = df.copy()
    tabla_pequena = calculo.copy()
    if tabla_pequena.empty:
        return tabla_grande
    for i in range(len(tabla_pequena)):
        fecha_pequena = tabla_pequena.iloc[i, 0]
        nuevo_valor = tabla_pequena.iloc[i, -1]
        indice_fila = tabla_grande[tabla_grande.iloc[:, 0]
                                   == fecha_pequena].index

        if not indice_fila.empty:
            tabla_grande.at[indice_fila[0],
                            tabla_grande.columns[2]] = nuevo_valor
    return tabla_grande


def calcular_suma(df):
    antepenultima_columna = df.columns[-3]
    ultima_fecha = df['date'].iloc[-1]
    suma_ultima_columna = df.iloc[:, -1].sum()
    nueva_tabla = pd.DataFrame({
        'date': [ultima_fecha],
        f'{antepenultima_columna}': [suma_ultima_columna]
    })
    return nueva_tabla


def tabla_final(df_list):
    if not df_list:
        return pd.DataFrame(columns=[
            'date',
            'Departamento',
            'Cod. Departamento',
            'Municipio',
            'Localidad',
            'avg_pre_downloadspeed',
            'avg_pre_uploadspeed',
            'avg_pre_ping',
            'avg_pre_jitter',
            'avg_pre_packetloss'
        ])
    for df in df_list:
        df['date'] = pd.to_datetime(df['date']).dt.date
    merged_df = df_list[0]
    for df in df_list[1:]:
        merged_df = merged_df.merge(df, on='date', how='outer')
    return merged_df


def renombrar_columnas(df):
    nuevos_nombres = {
        'samples_dl': 'samples_pre_dl',
        'avg_downloadspeed': 'avg_pre_downloadspeed',
        'peso_avg_downloadspeed': 'peso_avg_pre_downloadspeed',
        'ponderado_avg_downloadspeed': 'ponderado_avg_pre_downloadspeed',
        'samples_ul': 'samples_pre_ul',
        'avg_uploadspeed': 'avg_pre_uploadspeed',
        'peso_avg_uploadspeed': 'peso_avg_pre_uploadspeed',
        'ponderado_avg_uploadspeed': 'ponderado_avg_pre_uploadspeed',
        'samples_pg': 'samples_pre_pg',
        'avg_ping': 'avg_pre_ping',
        'peso_avg_ping': 'peso_avg_pre_ping',
        'ponderado_avg_ping': 'ponderado_avg_pre_ping',
        'samples_jt': 'samples_pre_jt',
        'avg_jitter': 'avg_pre_jitter',
        'peso_avg_jitter': 'peso_avg_pre_jitter',
        'ponderado_avg_jitter': 'ponderado_avg_pre_jitter',
        'samples_pl': 'samples_pre_pl',
        'avg_packetloss': 'avg_pre_packetloss',
        'peso_avg_packetloss': 'peso_avg_pre_packetloss',
        'ponderado_avg_packetloss': 'ponderado_avg_pre_packetloss'
    }
    df = df.rename(columns=nuevos_nombres)
    return df


def extract_number(locd_filter):
    if locd_filter.isdigit():
        return locd_filter
    else:
        locd_parts = locd_filter.rsplit(' - ', 1)
        if len(locd_parts) > 1:
            return locd_parts[1]
        else:
            print(
                f"Error: locd_filter '{locd_filter}' no contiene el separador esperado ' - '")
            return None


def merge_dataframes_on_common_columns(df1, df2):
    if not isinstance(df1, pd.DataFrame):
        return df2
    if not isinstance(df2, pd.DataFrame):
        raise TypeError("df2 no es un DataFrame válido")
    if df1.columns.empty or df2.columns.empty:
        return df2
    common_columns = list(set(df1.columns).intersection(set(df2.columns)))
    for col in common_columns:
        if df1[col].dtype != df2[col].dtype:
            df1[col] = df1[col].astype(str)
            df2[col] = df2[col].astype(str)
    merged_df = pd.merge(df1, df2, on=common_columns,
                         how='outer', suffixes=('_left', '_right'))
    return merged_df
