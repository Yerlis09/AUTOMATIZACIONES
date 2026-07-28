from sqlalchemy import func
from datetime import datetime
from src.models.historico_atributos import HistoricoAtributos


def guardar_atributos_actualizados_en_bd(hl_actualizados: dict, db_session):
    """
    Guarda los datos nuevos de actualizaciones por capa en la base de datos.

    Args:
        hl_actualizados (dict): Diccionario con las sumas nuevas por capa.
        db_session: Sesión activa de SQLAlchemy.
    """
    for capa, valores in hl_actualizados.items():
        nuevo = HistoricoAtributos(
            capa=capa,
            cant_modelo=valores.get("total_modelo", 0),
            cant_fabricante=valores.get("total_fabricante", 0),
            cant_ip=valores.get("total_ip", 0),
            cant_nombre_oss=valores.get("total_nombre_oss", 0)
        )
        db_session.add(nuevo)

    db_session.commit()


def obtener_totales_por_todas_las_capas(db_session):
    """
    Devuelve la suma acumulada por capa y por atributo.

    Args:
        db_session: Sesión activa de SQLAlchemy.

    Returns:
        dict: Totales por cada capa ('HL3', 'HL4', 'HL5').
    """
    resultados = db_session.query(
        HistoricoAtributos.capa,
        func.sum(HistoricoAtributos.cant_modelo).label("total_modelo"),
        func.sum(HistoricoAtributos.cant_fabricante).label("total_fabricante"),
        func.sum(HistoricoAtributos.cant_ip).label("total_ip"),
        func.sum(HistoricoAtributos.cant_nombre_oss).label("total_nombre_oss")
    ).group_by(HistoricoAtributos.capa).all()

    resumen = {}
    for fila in resultados:
        resumen[fila.capa] = {
            "total_modelo": fila.total_modelo or 0,
            "total_fabricante": fila.total_fabricante or 0,
            "total_ip": fila.total_ip or 0,
            "total_nombre_oss": fila.total_nombre_oss or 0
        }

    return resumen