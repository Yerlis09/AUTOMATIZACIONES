from sqlalchemy import Column, DateTime, Integer, Text, Boolean
from src.db.db_connect import Base

# Modelo para almacenar credenciales seguras
class InvTxProperties(Base):
    __tablename__ = 'inv_tx_properties'
    __table_args__ = {'schema': 'inv_tx'}
    rowid = Column(Integer, primary_key=True, autoincrement=True)
    type_properties = Column(Text, nullable=False)
    value_properties = Column(Text, nullable=False)
    create_date = Column(DateTime)
    is_active = Column(Boolean)
