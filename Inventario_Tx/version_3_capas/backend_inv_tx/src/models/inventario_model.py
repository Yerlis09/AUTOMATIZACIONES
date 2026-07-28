class InventarioModel:
    def __init__(self, clave_h, clave_n):
        self.clave_h = clave_h
        self.clave_n = clave_n


    def obtener_consultas(self, servicio):
        return {
                "MaximoNoNokia": servicio.obtener_elementos_maximo_no_nokia,
                "MaximoNoHuawei": servicio.obtener_elementos_maximo_no_huawei,
                "MaximoNokia": servicio.obtener_elementos_maximo_nokia,
                "MaximoHuawei": servicio.obtener_elementos_maximo_huawei,
                "NokiaNoMaximo": servicio.obtener_elementos_nokia_no_maximo,
                "HuaweiNoMaximo": servicio.obtener_elementos_huawei_no_maximo,
                "NombreNoIp_Huawei": servicio.obtener_elementos_coinciden_nombre_no_ip_maximo_huawei,
                "IpNoNombre_Huawei": servicio.obtener_elementos_coinciden_ip_no_nombre_maximo_huawei,
                "NombreNoIp_Nokia": servicio.obtener_elementos_coinciden_nombre_no_ip_maximo_nokia,
                "IpNoNombre_Nokia": servicio.obtener_elementos_coinciden_ip_no_nombre_maximo_nokia,
                "IpInvalidas_Nokia": servicio.obtener_elementos_maximo_ip_invalidas_o_vacias_nokia,
                "IpInvalidas_Huawei": servicio.obtener_elementos_maximo_ip_invalidas_o_vacias_huawei,
                "IpMenor192_Huawei": servicio.obtener_elementos_ip_menor_192_huawei,
                "NoContieneClaveH_Huawei": servicio.obtener_elementos_no_contiene_clave_huawei_maximo,
                "NoContieneClaveN_Nokia": servicio.obtener_elementos_no_contiene_clave_nokia_maximo,
                "UbiFilaVacio_Huawei": servicio.obtener_elementos_que_ubi_fila_este_vacio_huawei,
                "UbiFilaVacio_Nokia": servicio.obtener_elementos_que_ubi_fila_este_vacio_nokia,
                "IpRepetidas_Huawei": servicio.obtener_ip_repetidas_huawei,
                "CinumRepetidos_Huawei": servicio.obtener_cinum_repetidas_huawei,
                "IpRepetidas_Nokia": servicio.obtener_ip_repetidas_nokia,
                "CinumRepetidos_Nokia": servicio.obtener_cinum_repetidas_nokia,
                "CilocationVacioHuawei": servicio.obtener_elementos_cilocation_vacio_huawei,
                "CilocationVacioNokia": servicio.obtener_elementos_cilocation_vacio_nokia,
                "ElementosSiniestradosHuawei": servicio.obtener_elementos_siniestros_huawei,
                "ElementosSiniestradosNokia": servicio.obtener_elementos_siniestros_nokia
            }


    def obtener_descripciones_sheet_name(self):
        """Devuelve una lista de descripciones con las posibles discrepancias para una capa dada."""
        return {
            "MaximoNoNokia" : "En Máximo pero no en gestor Nokia",
            "MaximoNoHuawei": "En Máximo pero no en gestor Huawei",
            "MaximoNokia": "Máximo y Nokia",
            "MaximoHuawei": "Máximo y Huawei",
            "NokiaNoMaximo": "En gestor Nokia pero no en Máximo",
            "HuaweiNoMaximo": "En gestor Huawei pero no en Máximo",
            "NombreNoIp_Huawei": "Nombre coincide, IP difiere en gestor Huawei",
            "IpNoNombre_Huawei": "IP coincide, nombre difiere en gestor Huawei",
            "NombreNoIp_Nokia": "Nombre coincide, IP difiere en gestor Nokia",
            "IpNoNombre_Nokia": "IP coincide, nombre difiere en gestor Nokia",
            "IpInvalidas_Nokia": "IP inválidas o vacías en gestor Nokia",
            "IpInvalidas_Huawei": "IP inválidas o vacías en gestor Huawei",
            "IpMenor192_Huawei": "IP menor a 192 (Huawei)",
            "NoContieneClaveH_Huawei": f"CINUM sin '{self.clave_h}' (Huawei)",
            "NoContieneClaveN_Nokia": f"CINUM sin '{self.clave_n}' (Nokia)",
            "UbiFilaVacio_Huawei": "'ubi_fila' vacío (Huawei)",
            "UbiFilaVacio_Nokia": "'ubi_fila' vacío (Nokia)",
            "IpRepetidas_Huawei": "IP repetidos (Huawei)",
            "CinumRepetidos_Huawei": "CINUM repetidos (Huawei)",
            "IpRepetidas_Nokia": "IP repetidos (Nokia)",
            "CinumRepetidos_Nokia": "CINUM repetidos (Nokia)",
            "CilocationVacioHuawei": "CILOCATION vacío (Huawei)",
            "CilocationVacioNokia": "CILOCATION vacío (Nokia)",
            "ElementosSiniestradosHuawei": "Siniestrados (Huawei)",
            "ElementosSiniestradosNokia": "Siniestrados (Nokia)"
        }
    
    def obtener_descripciones(self):
        """Devuelve una lista de descripciones con las posibles discrepancias para una capa dada."""
        return [
            "En Máximo pero no en gestor Nokia",
            "En Máximo pero no en gestor Huawei",
            "Máximo y Nokia",
            "Máximo y Huawei",
            "En gestor Nokia pero no en Máximo",
            "En gestor Huawei pero no en Máximo",
            "Nombre coincide, IP difiere en gestor Huawei",
            "IP coincide, nombre difiere en gestor Huawei",
            "Nombre coincide, IP difiere en gestor Nokia",
            "IP coincide, nombre difiere en gestor Nokia",
            "IP inválidas o vacías en gestor Nokia",
            "IP inválidas o vacías en gestor Huawei",
            "IP menor a 192 (Huawei)",
            f"CINUM sin '{self.clave_h}' (Huawei)",
            f"CINUM sin '{self.clave_n}' (Nokia)",
            "'ubi_fila' vacío (Huawei)",
            "'ubi_fila' vacío (Nokia)",
            "IP repetidos (Huawei)",
            "CINUM repetidos (Huawei)",
            "IP repetidos (Nokia)",
            "CINUM repetidos (Nokia)",
            "CILOCATION vacío (Huawei)",
            "CILOCATION vacío (Nokia)",
            "Siniestrados (Huawei)",
            "Siniestrados (Nokia)"
        ]


    def obtener_hojas_complemen(self, servicio):
        return {
            "NombreNoIp_Huawei": servicio.obtener_elementos_por_coincidencia_nombre_no_ip_maximo_huawei,
            "IpNoNombre_Huawei":  servicio.obtener_elementos_por_coincidencia_ip_no_nombre_maximo_huawei,
            "NombreNoIp_Nokia": servicio.obtener_elementos_por_coincidencia_nombre_no_ip_maximo_nokia,
            "IpNoNombre_Nokia": servicio.obtener_elementos_por_coincidencia_ip_no_nombre_maximo_nokia,
            "NoContieneClaveH_Huawei": servicio.obtener_elementos_por_coincidencia_ip_no_nombre_maximo_huawei,
            "NoContieneClaveN_Nokia": servicio.obtener_elementos_por_coincidencia_ip_no_nombre_maximo_nokia,
            "IpInvalidas_Nokia": servicio.obtener_elementos_por_coincidencia_nombre_no_ip_maximo_nokia,
            "IpInvalidas_Huawei": servicio.obtener_elementos_por_coincidencia_nombre_no_ip_maximo_huawei                 
            }