from sqlalchemy import Column, DateTime, Integer, String
from src.db.db_connect import Base

# Modelo para almacenar credenciales seguras
class HistoricoAtributos(Base):
    __tablename__ = 'historico_atributos'
    __table_args__ = {'schema': 'inv_tx'}
    rowid = Column(Integer, primary_key=True, autoincrement=True)
    capa = Column(String(20), nullable=True)
    cant_modelo = Column(Integer, nullable=True)
    cant_fabricante = Column(Integer, nullable=True)
    cant_ip = Column(Integer, nullable=True)
    cant_nombre_oss = Column(Integer, nullable=True)
    create_date = Column(DateTime, nullable=True)
