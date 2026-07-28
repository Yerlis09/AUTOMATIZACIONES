import logging
import sys

def setup_logger(log_filename="log.log"):
    # Configurar logger base
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)

    # Formatter para el log
    formatter = logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
    )

    # Console handler (para imprimir logs en consola)
    console_handler = logging.StreamHandler(stream=sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # File handler (para escribir logs en archivo)
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Agregar manejadores al logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
