// permissions.ts
type PermissionMap = {
  [role: string]: {
    [feature: string]: boolean;
  };
};

export const permissions: PermissionMap = {
  AuraAdmin: {
    cobertura: true,
    socVozDispositivo: true,
    socVozDetalle: true,
    socVozServVoz: true,
    socVozAplicacion: true,
    socVozVerDetalle: true,
    socDatosDispositivo: true,
    socDatosCeldasServ: true,
    socDatosVerDetalle: true,
    acbtMaximo: true,
    resumen: true,
  },
  AuraQA: {
    cobertura: true,
    socVozDispositivo: true,
    socVozDetalle: true,
    socVozServVoz: true,
    socVozAplicacion: true,
    socVozVerDetalle: true,
    socDatosDispositivo: true,
    socDatosCeldasServ: true,
    socDatosVerDetalle: true,
    acbtMaximo: true,
    resumen: true,
  },
  AuraTec: {
    cobertura: true,
    socVozDispositivo: true,
    socVozDetalle: true,
    socVozServVoz: true,
    socVozAplicacion: true,
    socVozVerDetalle: true,
    socDatosDispositivo: true,
    socDatosCeldasServ: true,
    socDatosVerDetalle: true,
    acbtMaximo: true,
    resumen: true,
  },
  AuraUser: {
    cobertura: true,
    socVozDispositivo: false,
    socVozDetalle: false,
    socVozServVoz: false,
    socVozAplicacion: false,
    socVozVerDetalle: false,
    socDatosDispositivo: false,
    socDatosCeldasServ: false,
    socDatosVerDetalle: false,
    acbtMaximo: false,
    resumen: true,
  },
  Aura_Aliados_B2B: {
    cobertura: true,
    socVozDispositivo: false,
    socVozDetalle: false,
    socVozServVoz: false,
    socVozAplicacion: false,
    socVozVerDetalle: false,
    socDatosDispositivo: false,
    socDatosCeldasServ: false,
    socDatosVerDetalle: false,
    acbtMaximo: false,
    resumen: true,
  },
  Aura_Aliados_B2C: {
    cobertura: true,
    socVozDispositivo: false,
    socVozDetalle: false,
    socVozServVoz: false,
    socVozAplicacion: false,
    socVozVerDetalle: false,
    socDatosDispositivo: false,
    socDatosCeldasServ: false,
    socDatosVerDetalle: false,
    acbtMaximo: false,
    resumen: true,
  },
};

export const hasPermission = (role: string, feature: string): boolean => {
  return permissions[role]?.[feature] ?? false;
};
