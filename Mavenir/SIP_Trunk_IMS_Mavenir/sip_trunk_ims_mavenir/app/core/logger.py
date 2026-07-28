# app/core/logger.py
from pathlib import Path
import logging

# Logger para todo lo relacionado con Mavenir
mavenir_logger = logging.getLogger("mavenir")

if not mavenir_logger.handlers:
    # Nivel por defecto (puedes subirlo a WARNING si no quieres INFO)
    mavenir_logger.setLevel(logging.INFO)

    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # Archivo general de logs HTTP contra Mavenir
    log_file = logs_dir / "mavenir_http.log"

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    formatter = logging.Formatter(
        "%(asctime)s;%(levelname)s;%(message)s"
    )
    file_handler.setFormatter(formatter)

    mavenir_logger.addHandler(file_handler)
