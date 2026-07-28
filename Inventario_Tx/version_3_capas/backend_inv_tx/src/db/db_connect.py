"""Archivo donde se configura todo lo relacionado a la BD"""
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Configuración del logger
logger = logging.getLogger(__name__)

# Declarar la clase base para el mapeo de objetos-relacionales utilizando SQLAlchemy.
Base = declarative_base()

# Función para crear el motor de conexion
def get_engine(string_db_postgresql):
    """
    Crea el motor de conexión para PostgreSQL usando las propiedades contenidas
    en el diccionario inv_tx_properties_dict.
    
    Se espera que el diccionario contenga al menos las siguientes claves:
      - "string_db_server": String de conexion a la bd el cual contiene user, pass, host, port y dbname.
    
    Si el diccionario está vacío, se lanza una excepción y se retorna None.
    """
    try:
    # Validar que el diccionario no esté vacío
        if not string_db_postgresql:
            raise ValueError("string_db_postgresql está vacío. Abortando la creación del engine.")

        # Crear y retornar el engine de SQLAlchemy
        engine = create_engine(string_db_postgresql)
        logger.info("Engine creado exitosamente.")
        return engine
    except Exception as e:
        logger.error("Error al crear el engine: %s", e)
        return None


def get_session(engine):
    """
    Crea y devuelve una instancia de sesión para interactuar con la base de datos.

    Esta función configura un objeto sessionmaker utilizando el motor (engine) proporcionado.
    El sessionmaker se encarga de gestionar la conexión a la base de datos y de coordinar las
    transacciones y operaciones CRUD (crear, leer, actualizar, eliminar) de forma eficiente.
    
    Se configuran las opciones 'autocommit' y 'autoflush' en False para asegurar que:
      - Los cambios realizados en la sesión sean confirmados explícitamente mediante commit(),
      - No se sincronicen automáticamente los cambios pendientes con la base de datos, evitando
        inconsistencias durante la manipulación de datos.

    Parámetros:
        engine (Engine): Objeto de SQLAlchemy Engine que representa la conexión a la base de datos.
                          Este objeto es el vínculo entre la sesión y la base de datos.

    session (Session): Instancia de Session, la cual se utiliza para realizar consultas y transacciones
                           en la base de datos. Retorna None en caso de error.ncia de Session, la cual se utiliza para realizar consultas y transacciones
                           en la base de datos.
    """
    try:
        Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        session = Session()
        return session
    except Exception as e:
        logger.error("Error al crear la sesión: %s", e)
        return None
