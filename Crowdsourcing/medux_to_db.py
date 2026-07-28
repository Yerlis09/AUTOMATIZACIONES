import logging
from datetime import datetime, timedelta
import pandas as pd
from sqlalchemy import create_engine, text
import os
import sys
try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:
    import tomli as tomllib  # Python <=3.10

from utils.decrypt import decrypt
import utils.database as db
import utils.medux_api as mdx

# =========================================================
# CONSTANTS
# =========================================================

month_names = {
    1: "enero", 2: "febrero", 3: "marzo", 4: "abril",
    5: "mayo", 6: "junio", 7: "julio", 8: "agosto",
    9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"
}

filter_columns = [
    "Accuracy", "Latitude", "Longitude", "City", "@timestamp", "UniqueID",
    "DailyHour", "HourRange", "Platform", "Manufacturer", "Model", "ModelName",
    "SdkVersion", "AppVersion", "OSVersion", "CellID", "LteSectorId",
    "LteENBId", "TAC", "LteRsrp", "LteRsrq", "LteCqi", "DPTO_CODE", "DPTO_NAME",
    "DPTO_MPIO_CODE", "MPIO_NAME", "LOCD_CODE", "LOCD_NAME", "SimOperator",
    "MSISDN", "Scope", "SubScope", "DownloadTraffic", "TriggerType",
    "UploadTraffic", "TotalTraffic", "TestType", "Domain", "PacketLoss",
    "Ping", "Jitter", "DownloadSpeed", "UploadSpeed", "TestStatus",
    "localDateString"
]

columns_to_float = [
    "Accuracy", "Latitude", "Longitude", "DownloadTraffic",
    "UploadTraffic", "TotalTraffic", "PacketLoss",
    "DownloadSpeed", "UploadSpeed", "LOCD_CODE"
]

columns_to_int = [
    "DailyHour", "CellID", "LteSectorId", "LteENBId", "TAC",
    "LteRsrp", "LteRsrq", "LteCqi", "DPTO_CODE",
    "DPTO_MPIO_CODE", "SimOperator", "MSISDN", "Ping", "Jitter"
]

# =========================================================
# HELPERS
# =========================================================

def generate_date_range(first_date, last_date):
    first_date = datetime.strptime(first_date, "%Y-%m-%d") + timedelta(days=1)
    last_date = datetime.strptime(last_date, "%Y-%m-%d")

    dates = []
    current = first_date
    while current < last_date:
        dates.append(current.strftime("%Y-%m-%d"))
        current += timedelta(days=1)

    logging.info(f"Date range generated: {dates}")
    return dates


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


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    # --------------------------------------------------
    # LOGGING
    # --------------------------------------------------
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    LOG_FILE = os.path.join(BASE_DIR, "medux_to_db.log")

    logging.basicConfig(
        filename='medux_to_db.log',
        filemode='w',
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)
    logging.getLogger().addHandler(console)

    logging.info("===== MEDUX ETL PROCESS STARTED =====")

    try:
        # -------------------------------------------------
        # DB ENGINE
        # -------------------------------------------------
        creds = load_db_secrets()

        engine = create_engine(
            f"postgresql://{decrypt(creds['DB_USER'])}:"
            f"{decrypt(creds['DB_PASSWORD'])}@"
            f"{creds['HOST']}:{creds['PORT']}/"
            f"{creds['DATABASE']}"
        )

        today = datetime.now().strftime("%Y-%m-%d")
        bd_max_date = db.get_max_date("medux.records_summary")

        logging.info(f"Database max date: {bd_max_date}, Today: {today}")

        date_range = generate_date_range(bd_max_date, today)

        REMOTE_DB = "co_v3_speedtest_telefonica"
        LOCAL_DB = "Medux"

        for dl_date in date_range:
            logging.info(f"Processing date: {dl_date}")

            file_path, month_name = mdx.download_medux_file(
                dl_date, REMOTE_DB, LOCAL_DB
            )

            if not file_path or os.path.getsize(file_path) < 100:
                logging.warning(f"Invalid or empty file for {dl_date}")
                continue

            try:
                df = pd.read_csv(
                    file_path,
                    compression="gzip",
                    on_bad_lines="skip"
                )
            except EOFError:
                logging.error(f"Corrupted gzip file detected for {dl_date}. Skipping date.")
                continue
            except OSError as e:
                logging.error(f"Gzip read error for {dl_date}: {e}")
                continue

            df.columns = df.columns.str.strip()
            df = df[list(set(filter_columns) & set(df.columns))]

            df_obj = df.select_dtypes(["object"])
            df[df_obj.columns] = df_obj.apply(lambda x: x.str.strip())

            df["localDateString"] = (
                pd.to_datetime(df["@timestamp"], errors="coerce")
                - pd.Timedelta(hours=5)
            )

            df = df[df.TestStatus.isin(["OK", "ERROR"])]

            for col in columns_to_float:
                df[col] = pd.to_numeric(df[col], errors="coerce")

            for col in columns_to_int:
                df[col] = pd.to_numeric(df[col], errors="coerce", downcast="integer")

            df.columns = df.columns.str.lower()
            df.rename(columns={"@timestamp": "timestamp"}, inplace=True)

            table_name = f"{month_name}_{dl_date[:4]}"

            if not db.check_table_exists(table_name, "medux"):
                logging.error(f"Table {table_name} does not exist")
                continue

            with engine.begin() as conn:
                conn.execute(
                    text(
                        f"""
                        DELETE FROM medux.{table_name}
                        WHERE localdatestring::date = :d
                        """
                    ),
                    {"d": dl_date}
                )

            df.to_sql(
                name=table_name,
                schema="medux",
                con=engine,
                if_exists="append",
                index=False,
                chunksize=10000
            )

            db.insert_records_summary(table_name, dl_date)
            db.insert_ambit_summary(table_name, LOCAL_DB.lower(), dl_date, engine)

            logging.info(f"Finished date {dl_date}")

        logging.info("===== MEDUX ETL PROCESS COMPLETED SUCCESSFULLY =====")

    except Exception:
        logging.critical("Fatal error in MEDUX ETL", exc_info=True)
        sys.exit(1)

    finally:
        if engine:
            engine.dispose()
        logging.shutdown()
        sys.exit(0)
