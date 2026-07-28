from sqlalchemy import Boolean, Column, DateTime, Integer, String
from src.db.db_connect import Base

class InvTxDiscrepancy(Base):
    __tablename__ = 'inv_tx_discrepancy'
    __table_args__ = {'schema': 'inv_tx'}
    rowid = Column(Integer, primary_key=True, autoincrement=True)
    type_discrepancy = Column(String)
    dir_ip = Column(String)
    cinum = Column(String)
    capa = Column(String)
    fabricante = Column(String)
    modelo = Column(String)
    sitio_location_ne_alias = Column(String)
    status = Column(String)
    cilocation = Column(String)
    nombre_oss = Column(String)
    create_date = Column(DateTime)
    is_active = Column(Boolean)
    ubi_fila = Column(String)


    