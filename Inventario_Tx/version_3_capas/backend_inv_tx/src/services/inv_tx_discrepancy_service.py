from datetime import datetime
import logging
from sqlalchemy.sql import func
from sqlalchemy.orm import Session
from src.models.inv_tx_discrepancy import InvTxDiscrepancy  # asegúrate de importar el modelo

logger = logging.getLogger(__name__)


class InvTxDiscrepancyService:
    

    @staticmethod
    def obtener_fecha_discrepancia(db: Session, tipo_discrepancia: str, capa: str):
        """
        Retorna la fecha de detección más antigua, días sin corregir
        para una inconsistencia específica en la tabla inv_tx_discrepancy
        donde el estado es True.

        Args:
            db (Session): Sesión activa de SQLAlchemy.
            tipo_discrepancia (str): Tipo de inconsistencia (ej. 'NokiaNoMaximo').

        Returns:
            {'fecha_deteccion': str, 'dias_sin_corregir': int}
        """
        subquery = db.query(
            func.min(InvTxDiscrepancy.create_date).label('create_date')
        ).filter(
            InvTxDiscrepancy.type_discrepancy == tipo_discrepancia,
            InvTxDiscrepancy.is_active == True,
            InvTxDiscrepancy.capa == capa,
        ).scalar()

        if subquery:
            try:
                fecha = subquery.date() if isinstance(subquery, datetime) else subquery
                dias = (datetime.now().date() - fecha).days
                return {
                    'fecha_deteccion': fecha.strftime("%Y-%m-%d"),
                    'dias_sin_corregir': dias
                }
            except Exception as e:
                logger.warning("Error calculando días desde la fecha: %s", e)
                return {
                    'fecha_deteccion': '-',
                    'dias_sin_corregir': '-'
                }
        else:
            return {
                'fecha_deteccion': '-',
                'dias_sin_corregir': '-'
            }

