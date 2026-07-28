from sqlalchemy import DATE, Column, DateTime, String, Integer
from src.db.db_connect import Base

class InventarioMaximo(Base):
    __tablename__ = 'inventario_maximo'
    __table_args__ = {'schema': 'inv_tx'}
    rowid = Column(Integer, primary_key=True, autoincrement=True)
    id_maximo = Column(String)
    cinum = Column(String)
    status = Column(String)
    cilocation = Column(String)
    persongroup = Column(String)
    capa = Column(String)
    criticidad = Column(String)
    dir_ip = Column(String)
    fabricante = Column(String)
    id_bgp_mpls = Column(String)
    modelo = Column(String)
    nombre_oss = Column(String)
    obsolescencia = Column(String)
    parchado = Column(String)
    sitio = Column(String)
    tipo_sitio = Column(String)
    ubi_fila = Column(String)
    create_date = Column(DateTime)

    def to_dict_transf(self):
        columns = ['id_maximo', 'cinum', 'status', 'cilocation', 'persongroup', 'capa', 'criticidad',
                   'dir_ip', 'fabricante', 'id_bgp_mpls', 'modelo', 'nombre_oss', 'obsolescencia', 'parchado',
                   'sitio', 'tipo_sitio', 'ubi_fila', 'create_date']
        return {column: getattr(self, column) for column in columns}
        

    def to_dict(self):
        columns = ['dir_ip', 'cinum', 'capa', 'fabricante', 'modelo', 'sitio', 'status', 'cilocation', 'nombre_oss', 'ubi_fila']
        return {column: getattr(self, column) for column in columns}
    