"""Archivo donde se realiza las consultas correspondientes al inventario maximo y gestores tx"""
from sqlalchemy import and_, not_, or_, select, text
from sqlalchemy.sql import func
from sqlalchemy.orm import Session
from src.models.gestor_huawei import GestorHuawei
from src.models.gestor_nokia import GestorNokia
from src.models.inventario_maximo import InventarioMaximo


class InventarioHL4Service:
    """Esta clase proporciona métodos para realizar consultas específicas sobre los elementos
    del inventario de la capa HL4 en el sistema, comparando su presencia o ausencia en las tablas 
    correspondientes a los gestores de Nokia y Huawei. Las consultas incluyen validaciones basadas 
    en direcciones IP, estado operativo, fabricante, y otros atributos relevantes para la capa HL4."""

    # Expresión regular que valida direcciones IPv4 dentro del rango privado 10.x.x.x,
    # donde el primer octeto es fijo (10) y los siguientes octetos están limitados a ciertos rangos:
    # - El primer octeto después de 10 debe estar entre 0 y 255, pero con restricciones adicionales.
    # - El segundo y tercer octeto deben estar entre 0 y 255, sin exceder estos valores.
    REGEX_IPV4 = r'^(10\.(2[0-5][0-9]|1[0-9]{2}|[1-9]?[0-9])\.(25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])\.(25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9]))$'

    @staticmethod
    def obtener_elementos_maximo_no_nokia(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que estan en maximo y que no estan en nokia"""

        return db.query(InventarioMaximo).filter(
            # Valida que la IP tenga un formato de IP valido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el nombre cinum contenga N40
            InventarioMaximo.cinum.like('%N40%'),
            InventarioMaximo.capa == 'HL4',  # Valida que la capa sea igual a HL4
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            ~db.query(GestorNokia).filter(GestorNokia.id_gestor_n ==
                                          InventarioMaximo.id_maximo).exists(),
        ).all()


    @staticmethod
    def obtener_elementos_maximo_no_huawei(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que estan en maximo y que no estan en nokia"""
        return db.query(InventarioMaximo).filter(
            # Valida que la IP tenga un formato de IP valido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el nombre cinum contenga N50
            InventarioMaximo.cinum.like('%H40%'),
            InventarioMaximo.capa == 'HL4',  # Valida que la capa sea igual a HL5
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            func.inet(InventarioMaximo.dir_ip) >= func.inet(
                '10.192.0.0'),
            ~db.query(GestorHuawei).filter(GestorHuawei.id_gestor_h ==
                                          InventarioMaximo.id_maximo).exists()
        ).all()

    @staticmethod
    def obtener_elementos_maximo_nokia(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que esten tanto en maximo como en nokia."""
        return db.query(InventarioMaximo).filter(
            InventarioMaximo.capa == 'HL4',  # Valida que la capa sea igual a HL4
            # Valida que la IP tenga un formato de IP valido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el nombre cinum contenga N40
            InventarioMaximo.cinum.like('%N40%'),
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            db.query(GestorNokia).filter(GestorNokia.id_gestor_n ==
                                         InventarioMaximo.id_maximo).exists()
        ).all()

    @staticmethod
    def obtener_elementos_maximo_huawei(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que esten tanto en maximo como en huawei."""
        # Subconsulta para obtener IDs de GestorHuawei que cumplen la condición
        subquery = select(GestorHuawei.id_gestor_h).filter(
            and_(
                GestorHuawei.id_gestor_h == InventarioMaximo.id_maximo,
                func.inet(GestorHuawei.ne_ip_address) >= func.inet(
                    '10.192.0.0')  # IP mayor o igual a 10.192.0.0
            )).subquery()

        # Consulta principal que filtra usando la subconsulta
        return db.query(InventarioMaximo).filter(
            InventarioMaximo.capa == 'HL4',  # Valida que la capa sea igual a HL4
            # Valida que la IP tenga un formato válido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el nombre cinum contenga H40
            InventarioMaximo.cinum.like('%H40%'),
            InventarioMaximo.status == 'OPERATING',  # Valida que el estado sea OPERATING
            # Uso explícito de select() en subconsulta
            InventarioMaximo.id_maximo.in_(select(subquery.c.id_gestor_h))
        ).all()

    @staticmethod
    def obtener_elementos_nokia_no_maximo(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que esten en nokia y no esten en maximo."""
        return db.query(GestorNokia).filter(
            # Filtrar por los elementos cuyo campo 'shelf_class' sea 'Router Chassis' o 'Unknown'
            GestorNokia.shelf_class.in_(['Router Chassis', 'Unknown']),
            # Filtrar por los elementos cuyo 'site_name' contenga 'N40'
            GestorNokia.site_name.like('%N40%'),
            # Valida que la IP tenga un formato de IP valido
            GestorNokia.site_id.op('~')(InventarioHL4Service.REGEX_IPV4),
            ~db.query(GestorNokia).filter(InventarioMaximo.id_maximo ==
                                          GestorNokia.id_gestor_n).exists()
        ).all()

    @staticmethod
    def obtener_elementos_huawei_no_maximo(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que esten en huawei y no esten en maximo."""
        return db.query(GestorHuawei).filter(
            # Filtrar por los elementos cuyo 'ne_name' contenga 'H40'
            GestorHuawei.ne_name.like('%H40%'),
            # Valida que la IP tenga un formato de IP valido
            GestorHuawei.ne_ip_address.regexp_match(
                InventarioHL4Service.REGEX_IPV4),
            and_(
                func.inet(GestorHuawei.ne_ip_address) >= func.inet(
                    '10.192.0.0')  # validar que IP sea mayor o igual a 10.192.0.0
            ),
            ~db.query(InventarioMaximo).filter(InventarioMaximo.id_maximo ==
                                               GestorHuawei.id_gestor_h).exists()
        ).all()

    @staticmethod
    def obtener_elementos_coinciden_nombre_no_ip_maximo_huawei(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        donde el nombre coincide pero la ip no coinciden en maximo vs huawei."""
        subquery = db.query(GestorHuawei).filter(
            GestorHuawei.ne_name == InventarioMaximo.cinum,  # Coincidencia en nombre
            GestorHuawei.ne_ip_address != InventarioMaximo.dir_ip  # IPs diferentes
        ).exists()

        return db.query(InventarioMaximo).filter(
            InventarioMaximo.capa == 'HL4',  # Valida que la capa sea igual a HL4
            # Valida que la IP tenga un formato de IP valido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            func.inet(InventarioMaximo.dir_ip) >= func.inet(
                '10.192.0.0'),  # validar que IP sea mayor o igual a 10.192.0.0
            subquery  # Verificación de la subconsulta
        ).all()

    @staticmethod
    def obtener_elementos_por_coincidencia_nombre_no_ip_maximo_huawei(db: Session, elementos_no_coinciden_ip):
        """Función que toma los elementos no coincidentes (nombre) de la función anterior y
        realiza la consulta en base a esos elementos, extrayendo los registros completos de 'inventario_maximo'."""

        # Obtener todos los 'cinum' de los registros no coincidentes
        cinum_list = [elem.cinum for elem in elementos_no_coinciden_ip]

        # Ahora usar esos 'cinum' para hacer una nueva consulta en inventario_maximo
        return db.query(GestorHuawei).filter(
            # Filtrar por los 'cinum' obtenidos
            GestorHuawei.ne_name.in_(cinum_list),
            # Valida que la capa sea igual a HL4
            GestorHuawei.ne_name.like('%H40%'),
            # Valida que la IP tenga un formato válido
            GestorHuawei.ne_ip_address.op('~')(InventarioHL4Service.REGEX_IPV4),
            func.inet(GestorHuawei.ne_ip_address) >= func.inet(
                '10.192.0.0')  # IP mayor o igual a 10.192.0.0
        ).all()

    @staticmethod
    def obtener_elementos_coinciden_ip_no_nombre_maximo_huawei(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        donde el nombre no coincide pero la ip si coinciden en maximo vs huawei."""
        subquery = db.query(GestorHuawei).filter(
            GestorHuawei.ne_ip_address == InventarioMaximo.dir_ip,  # IPs iguales
            GestorHuawei.ne_name != InventarioMaximo.cinum  # Nombres diferentes
        ).exists()

        return db.query(InventarioMaximo).filter(
            InventarioMaximo.capa == 'HL4',  # Valida que la capa sea igual a HL4
            # Valida que la IP tenga un formato de IP valido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            func.inet(InventarioMaximo.dir_ip) >= func.inet(
                '10.192.0.0'),  # validar que IP sea mayor o igual a 10.192.0.0
            subquery  # Verificación de la subconsulta
        ).all()
    
    @staticmethod
    def obtener_elementos_por_coincidencia_ip_no_nombre_maximo_huawei(db: Session, elementos_no_coinciden_nombre):
        """Función que toma los elementos no coincidentes (nombre) de la función anterior y
        realiza la consulta en base a esos elementos, extrayendo los registros completos de 'inventario_maximo'."""

        # Obtener todos los 'cinum' de los registros no coincidentes
        dir_ip_list = [elem.dir_ip for elem in elementos_no_coinciden_nombre]

        # Ahora usar esos 'cinum' para hacer una nueva consulta en inventario_maximo
        return db.query(GestorHuawei).filter(
            # Filtrar por los 'cinum' obtenidos
            GestorHuawei.ne_ip_address.in_(dir_ip_list ),
            # Valida que la capa sea igual a HL4
            GestorHuawei.ne_name.like('%H40%'),
            # Valida que la IP tenga un formato válido
            GestorHuawei.ne_ip_address.op('~')(InventarioHL4Service.REGEX_IPV4),
            func.inet(GestorHuawei.ne_ip_address) >= func.inet(
                '10.192.0.0')  # IP mayor o igual a 10.192.0.0
        ).all()

    @staticmethod
    def obtener_elementos_coinciden_nombre_no_ip_maximo_nokia(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        donde el nombre coincide pero la ip no coinciden en maximo vs nokia."""
        subquery = db.query(GestorNokia).filter(
            GestorNokia.name == InventarioMaximo.cinum,  # Coincidencia en nombre
            GestorNokia.site_id != InventarioMaximo.dir_ip,
            GestorNokia.shelf_class.in_(['Router Chassis', 'Unknown'])
        ).exists()

        return db.query(InventarioMaximo).filter(
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que la IP tenga un formato de IP valido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            func.inet(InventarioMaximo.dir_ip) >= func.inet(
                '10.192.0.0'),  # validar que IP sea mayor o igual a 10.192.0.0
            subquery  # Verificación de la subconsulta
        ).all()

    @staticmethod
    def obtener_elementos_por_coincidencia_nombre_no_ip_maximo_nokia(db: Session, elementos_no_coinciden_nombre):
        """Función que toma los elementos no coincidentes (nombre) de la función anterior y
        realiza la consulta en base a esos elementos, extrayendo los registros completos de 'inventario_maximo'."""

        # Obtener todos los 'cinum' de los registros no coincidentes
        cinum_list = [elem.cinum for elem in elementos_no_coinciden_nombre]

        # Ahora usar esos 'cinum' para hacer una nueva consulta en inventario_maximo
        return db.query(GestorNokia).filter(
            # Filtrar por los 'cinum' obtenidos
            GestorNokia.site_name.in_(cinum_list),
            # Valida que la capa sea igual a HL4
            GestorNokia.site_name.like('%N40%'),
            # Valida que la IP tenga un formato válido
            GestorNokia.site_id.op('~')(InventarioHL4Service.REGEX_IPV4),
            GestorNokia.shelf_class.in_(['Router Chassis', 'Unknown']),
        ).all()

    @staticmethod
    def obtener_elementos_coinciden_ip_no_nombre_maximo_nokia(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        donde el nombre no coincide pero la ip si coinciden en maximo vs nokia."""
        subquery = db.query(GestorNokia).filter(
            GestorNokia.site_id == InventarioMaximo.dir_ip,  # IPs iguales
            GestorNokia.name != InventarioMaximo.cinum,
            GestorNokia.shelf_class.in_(['Router Chassis', 'Unknown'])
        ).exists()

        return db.query(InventarioMaximo).filter(
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que la IP tenga un formato de IP valido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            func.inet(InventarioMaximo.dir_ip) >= func.inet(
                '10.192.0.0'),  # validar que IP sea mayor o igual a 10.192.0.0
            subquery  # Verificación de la subconsulta
        ).all()
    
    @staticmethod
    def obtener_elementos_por_coincidencia_ip_no_nombre_maximo_nokia(db: Session, elementos_no_coinciden_nombre):
        """Función que toma los elementos no coincidentes (nombre) de la función anterior y
        realiza la consulta en base a esos elementos, extrayendo los registros completos de 'inventario_maximo'."""

        # Obtener todos los 'cinum' de los registros no coincidentes
        dir_ip_list = [elem.dir_ip for elem in elementos_no_coinciden_nombre]

        # Ahora usar esos 'cinum' para hacer una nueva consulta en inventario_maximo
        return db.query(GestorNokia).filter(
            # Filtrar por los 'cinum' obtenidos
            GestorNokia.site_id.in_(dir_ip_list),
            # Valida que la capa sea igual a HL4
            GestorNokia.site_name.like('%N40%'),
            GestorNokia.shelf_class.in_(['Router Chassis', 'Unknown']),
            # Valida que la IP tenga un formato válido
            GestorNokia.site_id.op('~')(InventarioHL4Service.REGEX_IPV4),
        ).all()

    @staticmethod
    def obtener_elementos_maximo_ip_invalidas_o_vacias_nokia(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que presentan inconsistencias en la ip a pesar que tienen un estado operating en maximo."""
        return db.query(InventarioMaximo).filter(
            # Valida que la IP tenga un formato de IP valido
            ~InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el 'cinum' contenga N40
            InventarioMaximo.cinum.like('%N40%'),
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING'
        ).all()

    @staticmethod
    def obtener_elementos_maximo_ip_invalidas_o_vacias_huawei(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que presentan inconsistencias en la ip a pesar que tienen un estado operating en maximo."""
        return db.query(InventarioMaximo).filter(
            # Valida que la IP tenga un formato de IP valido
            ~InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el 'cinum' contenga H40
            InventarioMaximo.cinum.like('%H40%'),
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING'
        ).all()

    @staticmethod
    def obtener_elementos_ip_menor_192_huawei(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que presentan inconsistencias en la ip a pesar que tienen un estado operating en maximo."""

        return db.query(InventarioMaximo).filter(
            # Valida que la IP tenga un formato de IP valido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            func.inet(InventarioMaximo.dir_ip) <= func.inet(
                '10.192.0.0'),
            # Valida que el 'cinum' contenga H40
            InventarioMaximo.cinum.like('%H40%'),
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            InventarioMaximo.fabricante.ilike('huawei')
        ).all()

    @staticmethod
    def obtener_elementos_no_contiene_clave_huawei_maximo(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que en cinum no contienen H40 a pesar que son HL4 y su fabricante es huawei."""
        return db.query(InventarioMaximo).filter(
            # Valida que el 'cinum' no contenga H40
            ~InventarioMaximo.cinum.like('%H40%'),
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            InventarioMaximo.fabricante.ilike('huawei')
        ).all()

    @staticmethod
    def obtener_elementos_no_contiene_clave_nokia_maximo(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos registros
        que en cinum no contienen N40 a pesar que son HL4 y su fabricante es nokia."""
        return db.query(InventarioMaximo).filter(
            # Valida que el 'cinum' no contenga N40
            ~InventarioMaximo.cinum.like('%N40%'),
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            InventarioMaximo.fabricante.ilike('nokia')
        ).all()

    @staticmethod
    def obtener_elementos_que_ubi_fila_este_vacio_nokia(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos elementos HL4
        que ubi_fila este vacio."""
        return db.query(InventarioMaximo).filter(
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            # Valida que el 'cinum' contenga N40
            InventarioMaximo.cinum.like('%N40%'),
            InventarioMaximo.fabricante == 'NOKIA',
            or_(
                InventarioMaximo.ubi_fila is None,  # Para valores NULL
                InventarioMaximo.ubi_fila == '',   # Para valores vacíos
                InventarioMaximo.ubi_fila == 'NaN'
            ),
            db.query(GestorNokia).filter(GestorNokia.id_gestor_n ==
                                         InventarioMaximo.id_maximo).exists(),
        ).all()

    @staticmethod
    def obtener_elementos_que_ubi_fila_este_vacio_huawei(db: Session):
        """Función que retorna una consulta a la bd donde extrae aquellos elementos HL4
        que ubi_fila este vacio."""
        return db.query(InventarioMaximo).filter(
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que el estado de este registros sea igual a operating
            InventarioMaximo.status == 'OPERATING',
            # Valida que el 'cinum' contenga H40
            InventarioMaximo.cinum.like('%H40%'),
            InventarioMaximo.fabricante == 'HUAWEI',
            func.inet(InventarioMaximo.dir_ip) >= func.inet(
                '10.192.0.0'),
            or_(
                InventarioMaximo.ubi_fila is None,  # Para valores NULL
                InventarioMaximo.ubi_fila == '',   # Para valores vacíos
                InventarioMaximo.ubi_fila == 'NaN'
            ),
            db.query(GestorHuawei).filter(GestorHuawei.id_gestor_h ==
                                          InventarioMaximo.id_maximo).exists(),
        ).all()

    @staticmethod
    def obtener_ip_repetidas_huawei(db: Session):
        """
        Función que retorna todos los registros HL4 HUAWEI con direcciones IP repetidas
        en la tabla `inventario_maximo` que cumplen las condiciones especificadas.
        """
        # Subconsulta para obtener direcciones IP duplicadas
        subquery = (
            select(InventarioMaximo.dir_ip)
            .filter(
                and_(
                    InventarioMaximo.dir_ip.isnot(None),
                    InventarioMaximo.capa == 'HL4',
                    InventarioMaximo.status == 'OPERATING',
                    InventarioMaximo.fabricante == 'HUAWEI',
                    InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
                    text("inet(dir_ip) >= inet('10.192.0.0')"),  # Usamos text para inet directamente
                    InventarioMaximo.cinum.like('%H30%'),
                )
            )
            .group_by(InventarioMaximo.dir_ip)
            .having(text("COUNT(dir_ip) > 1"))  
            .subquery()
        )

        # Consulta principal para obtener todos los registros con direcciones IP duplicadas
        return db.query(InventarioMaximo).filter(InventarioMaximo.dir_ip.in_(select(subquery))).all()
    

    @staticmethod
    def obtener_cinum_repetidas_huawei(db: Session):
        """
        Función que retorna todos los registros HL4 HUAWEI con direcciones CINUM repetidas
        en la tabla `inventario_maximo` que cumplen las condiciones especificadas.
        """
        # Subconsulta para obtener direcciones IP duplicadas
        subquery = (
            select(InventarioMaximo.cinum)
            .filter(
                and_(
                    InventarioMaximo.cinum.isnot(None),
                    InventarioMaximo.capa == 'HL4',
                    InventarioMaximo.status == 'OPERATING',
                    InventarioMaximo.fabricante == 'HUAWEI',
                    InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
                    text("inet(dir_ip) >= inet('10.192.0.0')"),  # Usamos text para inet directamente
                    InventarioMaximo.cinum.like('%H30%'),
                )
            )
            .group_by(InventarioMaximo.cinum)
            .having(text("COUNT(cinum) > 1")) 
            .subquery()
        )

        # Consulta principal para obtener todos los registros con direcciones CINUM duplicadas
        return db.query(InventarioMaximo).filter(InventarioMaximo.cinum.in_(select(subquery))).all()
    

    @staticmethod
    def obtener_ip_repetidas_nokia(db: Session):
        """
        Función que retorna todos los registros HL4 NOKIA con direcciones IP repetidas
        en la tabla `inventario_maximo` que cumplen las condiciones especificadas.
        """
        # Subconsulta para obtener direcciones IP duplicadas
        subquery = (
            select(InventarioMaximo.dir_ip)
            .filter(
                and_(
                    InventarioMaximo.dir_ip.isnot(None),
                    InventarioMaximo.capa == 'HL4',
                    InventarioMaximo.status == 'OPERATING',
                    InventarioMaximo.fabricante == 'NOKIA',
                    InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
                    InventarioMaximo.cinum.like('%N40%'),
                )
            )
            .group_by(InventarioMaximo.dir_ip)
            .having(text("COUNT(dir_ip) > 1"))  
            .subquery()
        )
        # Consulta principal para obtener todos los registros con direcciones IP duplicadas
        return db.query(InventarioMaximo).filter(InventarioMaximo.dir_ip.in_(select(subquery))).all()
    
    @staticmethod
    def obtener_cinum_repetidas_nokia(db: Session):
        """
        Función que retorna todos los registros HL5 HUAWEI con direcciones CINUM repetidas
        en la tabla `inventario_maximo` que cumplen las condiciones especificadas.
        """
        # Subconsulta para obtener direcciones IP duplicadas
        subquery = (
            select(InventarioMaximo.cinum)
            .filter(
                and_(
                    InventarioMaximo.cinum.isnot(None),
                    InventarioMaximo.capa == 'HL4',
                    InventarioMaximo.status == 'OPERATING',
                    InventarioMaximo.fabricante == 'NOKIA',
                    InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
                    text("inet(dir_ip) >= inet('10.192.0.0')"),  # Usamos text para inet directamente
                    InventarioMaximo.cinum.like('%N40%'),
                )
            )
            .group_by(InventarioMaximo.cinum)
            .having(text("COUNT(cinum) > 1")) 
            .subquery()
        )

        # Consulta principal para obtener todos los registros con direcciones CINUM duplicadas
        return db.query(InventarioMaximo).filter(InventarioMaximo.cinum.in_(select(subquery))).all()
  
  
    @staticmethod
    def obtener_elementos_cilocation_vacio_huawei(db: Session):
        """Función que retorna una consulta a la BD donde extrae aquellos registros
        con cilocation vacío, nulo o 'NaN', que tengan estado 'OPERATING' en Maximo y sean de Huawei."""

        return db.query(InventarioMaximo).filter(
            # Valida que cilocation sea NULL, vacío o 'NaN'
            or_(
                InventarioMaximo.cilocation.is_(None),
                InventarioMaximo.cilocation == '',
                InventarioMaximo.cilocation.ilike('NaN')
            ),
            # Valida que la IP tenga un formato de IP válido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el 'cinum' contenga H50
            InventarioMaximo.cinum.like('%H40%'),
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que el estado de este registro sea igual a 'OPERATING'
            InventarioMaximo.status == 'OPERATING',
            # Filtra por fabricante Huawei
            InventarioMaximo.fabricante == 'HUAWEI',
        ).all()


    @staticmethod
    def obtener_elementos_cilocation_vacio_nokia(db: Session):
        """Función que retorna una consulta a la BD donde extrae aquellos registros
        con cilocation vacío, nulo o 'NaN', que tengan estado 'OPERATING' en Maximo y sean de Huawei."""

        return db.query(InventarioMaximo).filter(
            # Valida que cilocation sea NULL, vacío o 'NaN'
            or_(
                InventarioMaximo.cilocation.is_(None),
                InventarioMaximo.cilocation == '',
                InventarioMaximo.cilocation.ilike('NaN')
            ),
            # Valida que la IP tenga un formato de IP válido
            InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
            # Valida que el 'cinum' contenga H40
            InventarioMaximo.cinum.like('%N40%'),
            # Valida que la capa sea igual a HL4
            InventarioMaximo.capa == 'HL4',
            # Valida que el estado de este registro sea igual a 'OPERATING'
            InventarioMaximo.status == 'OPERATING',
            # Filtra por fabricante Huawei
            InventarioMaximo.fabricante.ilike('NOKIA')
        ).all()


    @staticmethod
    def obtener_elementos_siniestros_huawei(db: Session):
            """Función que retorna una consulta a la BD donde extrae aquellos registros
            siniestrados, que tengan estado 'OPERATING' en Maximo y sean de Huawei."""

            return db.query(InventarioMaximo).filter(
                # Valida que la IP tenga un formato de IP válido
                InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
                # Valida que el 'cinum' contenga H40
                InventarioMaximo.cinum.like('%H40%'),
                # Valida que la capa sea igual a HL5
                InventarioMaximo.capa == 'HL4-Sinistro',
                # Valida que el estado de este registro sea igual a 'OPERATING'
                InventarioMaximo.status == 'OPERATING',
                # Filtra por fabricante Huawei
                InventarioMaximo.fabricante.ilike('HUAWEI')
            ).all()


    @staticmethod
    def obtener_elementos_siniestros_nokia(db: Session):
            """Función que retorna una consulta a la BD donde extrae aquellos registros
            siniestrados, que tengan estado 'OPERATING' en Maximo y sean de Huawei."""

            return db.query(InventarioMaximo).filter(
                # Valida que la IP tenga un formato de IP válido
                InventarioMaximo.dir_ip.op('~')(InventarioHL4Service.REGEX_IPV4),
                # Valida que el 'cinum' contenga H40
                InventarioMaximo.cinum.like('%N40%'),
                # Valida que la capa sea igual a HL5
                InventarioMaximo.capa == 'HL4-Sinistro',
                # Valida que el estado de este registro sea igual a 'OPERATING'
                InventarioMaximo.status == 'OPERATING',
                # Filtra por fabricante Huawei
                InventarioMaximo.fabricante.ilike('NOKIA')
            ).all()
