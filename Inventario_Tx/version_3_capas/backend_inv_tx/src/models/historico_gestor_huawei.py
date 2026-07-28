from sqlalchemy import DATE, Column, DateTime, String, Integer
from src.db.db_connect import Base


class HistoricoGestorHuawei(Base):
    __tablename__ = 'historico_gestor_huawei'
    __table_args__ = {'schema': 'inv_tx'}
    rowid = Column(Integer, primary_key=True, autoincrement=True)
    id_gestor_h = Column(String)
    ne_id = Column(String)
    ne_name = Column(String)
    ne_type = Column(String)
    ne_ip_address = Column(String)
    ne_ipv6_address = Column(String)
    software_version = Column(String)
    ne_mac_address = Column(String)
    fibers_cables = Column(String)
    subnet = Column(String)
    subnet_path = Column(String)
    subrack_type = Column(String)
    ne_subtype = Column(String)
    communication_status = Column(String)
    administrative_status = Column(String)
    physical_location = Column(String)
    created_on = Column(String)
    ne_alias = Column(String)
    remarks = Column(String)
    patch_version_list = Column(String)
    lsr_id = Column(String)
    gateway_type = Column(String)
    gateway = Column(String)
    gateway_ip = Column(String)
    optical_ne = Column(String)
    life_cycle_status = Column(String)
    custom_label = Column(String)
    res_id = Column(String)
    native_id = Column(String)
    create_date = Column(DateTime)

    def to_dict(self):
        columns = ['ne_name', 'ne_type', 'ne_ip_address',
                   'ne_mac_address', 'physical_location', 'ne_alias', 'native_id']
        return {column: getattr(self, column) for column in columns}
