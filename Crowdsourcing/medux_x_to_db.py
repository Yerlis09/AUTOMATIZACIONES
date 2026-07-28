import logging
from datetime import datetime, timedelta
import os
import re
import json
import pandas as pd
import gzip
import sys
try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:
    import tomli as tomllib  # Python <=3.10
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

from utils.decrypt import decrypt
import utils.database as db
import utils.medux_api as mdx

# ======================================================
# CONSTANTS
# ======================================================

month_names = {
    1: "enero", 2: "febrero", 3: "marzo", 4: "abril",
    5: "mayo", 6: "junio", 7: "julio", 8: "agosto",
    9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"
}

columns_to_float = [
    "DownloadSpeed", "UploadSpeed", "Ping", "Jitter",
    "PacketLoss", "LteRsrp", "LteRsrq", "LteCqi"
]

columns_to_int = [
    "QuarterMonth", "DPTO_CODE", "DPTO_MPIO_CODE", "SCV",
    "TotalTestCount", "BackgroundTestCount",
    "ActiveUserTestCount", "AndroidTestCount",
    "iOSTestCount", "HarmonyTestCount",
    "PeakTestCount", "OffPeakTestCount",
    "ExclusionApplied", "LOCD_CODE", "KPICount",
    "TotalSubscribers_MPIO", "MinimumSamples_MPIO_Q",
    "IdealSamples_MPIO_Q", "TotalSubscribers_LOCD",
    "MinimumSamples_MPIO_M", "MinimumSamples_LOCD_Q",
    "IdealSamples_MPIO_M", "IdealSamples_LOCD_Q",
    "IdealSamples_DPTO_Q", "MinimumSamples_LOCD_M",
    "IdealSamples_LOCD_M", "MinimumSamples_RMPIO_Q",
    "MinimumSamples_DPTO_M", "IdealSamples_RMPIO_Q",
    "IdealSamples_DPTO_M", "MinimumSamples_RMPIO_M",
    "IdealSamples_RMPIO_M"
]

# ======================================================
# HELPERS
# ======================================================

def load_db_secrets():
    project_root = os.path.dirname(os.path.abspath(__file__))
    secrets_path = os.path.join(
        project_root,
        ".streamlit",
        "secrets.toml"
    )

    if not os.path.exists(secrets_path):
        raise FileNotFoundError(
            f"secrets.toml not found at: {secrets_path}"
        )

    with open(secrets_path, "rb") as f:
        secrets = tomllib.load(f)

    return secrets["db_credentials_interferencias"]

    secrets_path = os.path.join(
        os.path.expanduser("~"),
        "Documents",
        "Crowdsourcing",
        ".streamlit",
        "secrets.toml"
    )

    if not os.path.exists(secrets_path):
        raise FileNotFoundError(
            f"Secrets file not found at expected path: {secrets_path}"
        )

    with open(secrets_path, "rb") as f:
        secrets = tomllib.load(f)

    return secrets["db_credentials_interferencias"]

    secrets_path = os.path.join(
        os.path.expanduser("~"),
        "Documents",
        "Crowdsourcing",
        ".streamlit",
        "secrets.toml"
    )

    if not os.path.exists(secrets_path):
        raise FileNotFoundError(
            f"Secrets file not found at expected path: {secrets_path}"
        )

    with open(secrets_path, "rb") as f:
        secrets = tomllib.load(f)

    return secrets["db_credentials_interferencias"]
    secrets_path = os.path.expanduser("~/.streamlit/secrets.toml")
    if not os.path.exists(secrets_path):
        raise FileNotFoundError(f"Secrets file not found: {secrets_path}")

    with open(secrets_path, "rb") as f:
        secrets = tomllib.load(f)

    return secrets["db_credentials_interferencias"]


def extract_values(sample_group, substring):
    if not isinstance(sample_group, str):
        return False
    return bool(re.search(rf"{substring}-(\d+)", sample_group))


def generate_date_range(first_date, last_date):
    first_date = datetime.strptime(first_date, "%Y-%m-%d") + timedelta(days=1)
    last_date = datetime.strptime(last_date, "%Y-%m-%d")

    dates = []
    while first_date < last_date:
        dates.append(first_date.strftime("%Y-%m-%d"))
        first_date += timedelta(days=1)

    logging.info(f"[FECHAS] Días a procesar: {len(dates)}")
    return dates


def validar_gzip(file_path):
    try:
        with gzip.open(file_path, "rb") as f:
            while f.read(1024 * 1024):
                pass
        return True
    except Exception:
        return False


# ======================================================
# MAIN
# ======================================================

if __name__ == "__main__":

    # --------------------------------------------------
    # LOGGING
    # --------------------------------------------------
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    LOG_FILE = os.path.join(BASE_DIR, "medux_x_to_db.log")

    logging.basicConfig(
        filename='medux_x_to_db.log',
        filemode='w',
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)
    logging.getLogger().addHandler(console)

    logging.info("===== MEDUX X PIPELINE STARTED =====")

    engine = None

    try:
        # --------------------------------------------------
        # DB ENGINE
        # --------------------------------------------------
        creds = load_db_secrets()

        user = decrypt(creds["DB_USER"])
        logging.info("===== " + user + " =====")
        password = decrypt(creds["DB_PASSWORD"])
        logging.info("===== " + password + " =====")

        engine = create_engine(
            f"postgresql+psycopg2://{quote_plus(user)}:{quote_plus(password)}@"
            f"{creds['HOST']}:{creds['PORT']}/{creds['DATABASE']}"
            "?sslmode=require&client_encoding=UTF8"
        )

        today = datetime.now().strftime("%Y-%m-%d")
        bd_max_date = db.get_max_date("medux_x.ambit_summary")

        date_range = generate_date_range(bd_max_date, today)

        REMOTE_DB = "co_v3_speedtestsamplex_telefonica"
        LOCAL_DB = "medux_x"

        if not date_range:
            logging.warning("[PROCESO] No hay fechas pendientes.")
            sys.exit(0)

        for dl_date in date_range:
            logging.info(f"[PROCESO] Fecha {dl_date}")

            file_path, month_name = mdx.download_medux_file(
                dl_date, REMOTE_DB, "Medux_X"
            )

            if not file_path or not validar_gzip(file_path):
                logging.warning(f"[DATA] Archivo inválido para {dl_date}")
                continue

            df = pd.read_csv(file_path, compression="gzip")
            df = df[df["ISP"] == "Movistar Colombia"]
            df = df.drop(columns=["localDateString"], errors="ignore")
            df.columns = df.columns.str.strip()

            for col in columns_to_float:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors="coerce")

            for col in columns_to_int:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

            df_obj = df.select_dtypes(["object"])
            df[df_obj.columns] = df_obj.apply(lambda x: x.str.strip())

            for key in ["MPG", "LOCD", "RDPTO", "RMPIO"]:
                df[f"{key}_flag"] = df["SampleGroup"].apply(
                    lambda x, k=key: extract_values(x, k)
                )

            df["localdatestring"] = (
                pd.to_datetime(df["@timestamp"], utc=True)
                    .dt.tz_convert("America/Bogota")
                    .dt.tz_localize(None)
            )

            df.columns = df.columns.str.lower()
            df.rename(columns={"@timestamp": "timestamp"}, inplace=True)
            df.drop(columns=["_id"], errors="ignore", inplace=True)

            table_name = f"{month_name}_{dl_date[:4]}"

            if not db.check_table_exists(table_name, LOCAL_DB):
                logging.error(f"[DB] Tabla no existe: {table_name}")
                continue

            with engine.begin() as conn:
                conn.execute(
                    text(
                        f"""
                        DELETE FROM medux_x.{table_name}
                        WHERE localdatestring::date = :d
                        """
                    ),
                    {"d": dl_date}
                )

            df.to_sql(
                name=table_name,
                schema=LOCAL_DB,
                con=engine,
                if_exists="append",
                index=False,
                chunksize=10000
            )

            db.insert_ambit_summary(
                table_name=table_name,
                schema=LOCAL_DB,
                date=dl_date,
                engine=engine
            )

            logging.info(f"[DB] Insertado {len(df)} registros en {table_name}")

        with open(os.path.join(BASE_DIR, "medux_x_status.json"), "w") as f:
            json.dump({"success": True, "last_run": today}, f)

        logging.info("===== MEDUX X PIPELINE COMPLETED =====")

    except Exception:
        logging.critical("Fatal error in MEDUX X pipeline", exc_info=True)
        sys.exit(1)

    finally:
        if engine:
            engine.dispose()
        logging.shutdown()
        sys.exit(0)
