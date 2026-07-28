// ================== TYPES ==================

export type IncidentResponse = {
  status: string;
  detail: string | null;
  data: {
    "Cliente": string,
    "Línea Afectada": string,
    "Tipificación": string,
    "Originador": string,
    "Fecha creación": string,
    "Días transcurridos": number,
    "Latitud": number,
    "Longitud": number,
    "Notas": string,
    "Status": string
  };
};

export type CoverageResponse = {
  LTE?: TechnologyCoverage;
  UMTS?: TechnologyCoverage;
};

export type TechnologyCoverage = {
  type: string;
  features: Feature[];
  coverage_message?: string;
};

export type Feature = {
  type: string;
  geometry: Geometry;
  color: string;
  "Distancia (mt)": number;
  properties: CellProperties;
};

export type Geometry = {
  type: string;
  coordinates: number[][][];
};

export type CellProperties = {
  Sector: string;
  Nombre: string;
  Estado: string;
  Latitud: number;
  Longitud: number;
  Tecnologia: string;
  Banda: string;
  PCI: string;
  TE: string | null;
  TM: string | null;
  Azimut: number;
  "Centro Rad": string | null;
  "Altura SNM": string;
};

export type SocSummaryResponse = {
  Lasthappentime: string;
  FaultTimes: string;
  Causedescription: string;
  IMSI: string;
  Transaction: string;
  Firsthappentime: string;
  Failsceneid: string;
  Accesstype: string;
};

export type SocDetailResponse = {
  MNC: string;
  Roamingstatus: string;
  Devicemodel: string;
  Devicebrand: string;
  CauseDescription: string;
  Roamingoperator: string;
  IMSI: string;
  Begintime: string;
  Roamingdirection: string;
  Cell: string;
  Status: string;
  Failsceneid: string;
  PeerNumber: string;
  CI: string;
  Deviceswversion: string;
  IMEI: string;
  MCC: string;
  CallDuration: string;
  SAI_CGI_ECGI_DEC: string;
  DeviceOS: string;
  LAC: string;
  Accesstype: string;
  Endtime: string;
  Transaction: string;
  Cellname: string;
  statusforsrv: string;
  Roamingcountry: string;
  Apn: string;
};

export type SocCellsResponse = {
  cell_id: number;
  CINUM: string;
  Cellname: string;
  Accesstype: string;
  Cantidad: number;
  Total: number;
};

export type SocDeviceResponse = {
  device: {
    MSISDN: string;
    IMSI: string;
    Roaming: string;
    IMEI: string;
    DeviceModel: string;
    DeviceBrand: string;
    DeviceOS: string;
    DeviceMode: string;
    VoLTE: string;
    DeviceReplaceTime: string;
    DeviceReplace: string;
    OSChangeTime: string;
    OSChange: string;
    Type: string;
    "Customer Grade": string;
    Prepaid: string;
    "PRIMARY OFFERING": string;
    CEI: string;
  };
  events: SocEventCounter[];
};

export type SocEventCounter = {
  Counter: string;
  Value: string;
  unit: string;
};

export type IMSResponse = {
  estado_volte: string;
  valido: boolean;
  imsi: string;
  card_type: string;
  ue_register_at_ims: string;
  error: string | null;
};

export type MaximoResponse = {
  Semana: number;
  Celda: string;
  Servidora: string;
  "Users RRC Conn (Avg)": number;
  "Tph Cell DL (Mbps)": number;
  "PRB DL Avail": number;
  "PRB DL Used": number;
  CQI: number;
  "Banda-BW": string;
  "AC-BT": boolean;
  "BC-BT": boolean;
};

// ================== MOCKS ==================

export const mockIncident: IncidentResponse[] = [
  {
    status: "success",
    detail: null,
    data: {
        "Cliente": "IJ. Oscar Guerrero ",
        "Línea Afectada": "3164956456",
        "Tipificación": "COBERTURA O SENAL VOZ",
        "Originador": "RAUL GARCIA",
        "Fecha creación": "2024-12-10 01:25:05",
        "Días transcurridos": 189,
        "Latitud": 5.651895,
        "Longitud": -74.157205,
        "Notas": "Tiempo máximo de atención: 300 Horas de domingo a domingo las 24 horas\nTeléfono de contacto asesor/ originador: 3187073564\nSegmento: Empresas\nMarca y modelo del Telefono: Samsung A32\nDireccion en la que se presenta el error: 5.651895, -74.157205\nCoordenadas decimales Latitud: 5.653198\nCoordenadas decimales Longitud:  -74.156654\nTelefono de contacto alternativo: 3136621153 \nPQR: No\nEquipo Traido: No\nTipo documento: Nit\nNo documento del cliente: 800141397\nNombre del Cliente: IJ. Oscar Guerrero \nLinea que presenta la falla: 3164956456\nEmpresa: Policía Nacional\nFecha de portabilidad: \nTipo de Requerimiento: Validación de Cobertura por negociación B2B en curso\nDescripción de la solicitud: Cordial saludo, se solicita validar la cobertura de voz y datos en San Pablo de Borbur - Boyacá. El usuario manifiesta que se han presentado fallas en toda la zona indicando que los equipos se queda sin señal, refiere intermitencia en datos.\nCoordenadas: 5.653198, -74.156654,\t5.651895, -74.157205, 5.649861, -74.158889\ty 5.653494, -74.155732\nLineas: 3164956456 y 3177008351\nContactos para pruebas: IJ. Oscar Guerrero 3136621153 – PT. Maribel Casas 3134163421",
        "Status": "Assigned"
    }
  } 
];

export const mockCoverage: CoverageResponse = {
  LTE: {
    type: "FeatureCollection",
    coverage_message: "Excelente: RSRP(dBm) >= -90",
    features: [
      {
        type: "Feature",
        geometry: {
          type: "Polygon",
          coordinates: [
            [
              [-74.1197, 4.68183],
              [-74.11993043, 4.68246],
              [-74.1197, 4.68183]
            ]
          ]
        },
        color: "orange",
        "Distancia (mt)": 499.37,
        properties: {
          Sector: "L_BOG-000173_012",
          Nombre: "AVIANCA",
          Estado: "OPERATING",
          Latitud: 4.68183,
          Longitud: -74.1197,
          Tecnologia: "LTE",
          Banda: "AWS (2175.0)",
          PCI: "458",
          TE: "#ND",
          TM: null,
          Azimut: 140,
          "Centro Rad": null,
          "Altura SNM": "2553"
        }
      }
    ]
  },
  UMTS: {
    type: "FeatureCollection",
    coverage_message: "Excelente: RSCP(dBm) >= -85",
    features: [
      {
        type: "Feature",
        geometry: {
          type: "Polygon",
          coordinates: [
            [
              [-74.1207, 4.67035],
              [-74.12111479, 4.67087914],
              [-74.1207, 4.67035]
            ]
          ]
        },
        color: "blue",
        "Distancia (mt)": 866.90,
        properties: {
          Sector: "UC0705",
          Nombre: "BOSQUE DE MODELIA",
          Estado: "OPERATING",
          Latitud: 4.67035,
          Longitud: -74.1207,
          Tecnologia: "UMTS",
          Banda: "1900 (512.0)",
          PCI: "#ND",
          TE: "8",
          TM: "0",
          Azimut: 160,
          "Centro Rad": "24",
          "Altura SNM": "2550"
        }
      }
    ]
  }
};

export const mockSocSummary: SocSummaryResponse[] = [
  {
    Lasthappentime: "2025-05-15 21:58:19",
    FaultTimes: "3",
    Causedescription: "1000 Transaction Timeout",
    IMSI: "73212366684****",
    Transaction: "DNS_Other",
    Firsthappentime: "2025-05-15 08:21:33",
    Failsceneid: "-1,50,1000,1,0",
    Accesstype: "3G"
  },
  {
    Lasthappentime: "2025-05-15 21:57:29",
    FaultTimes: "13",
    Causedescription: "3 No Such Name",
    IMSI: "73212366684****",
    Transaction: "DNS_Other",
    Firsthappentime: "2025-05-15 06:56:56",
    Failsceneid: "-1,50,3,1,0",
    Accesstype: "3G"
  },
  {
    Lasthappentime: "2025-05-15 08:58:37",
    FaultTimes: "1",
    Causedescription: "10401 Reserved",
    IMSI: "73212366684****",
    Transaction: "HTTP_Other",
    Firsthappentime: "2025-05-15 08:58:37",
    Failsceneid: "-1,2,10401,1,0",
    Accesstype: "3G"
  }
];

export const mockSocDetail: SocDetailResponse[] = [
  {
    MNC: "123",
    Roamingstatus: "No Roaming",
    Devicemodel: "IPHONE 15 PRO MAX(A3106)",
    Devicebrand: "APPLE",
    CauseDescription: "--",
    Roamingoperator: "--",
    IMSI: "73212362702****",
    Begintime: "2025-05-15 17:03:29",
    Roamingdirection: "--",
    Cell: "732123A8B7633",
    Status: "Success",
    Failsceneid: "105,1,255,255,14",
    PeerNumber: "316651****",
    CI: "A8B7633",
    Deviceswversion: "08",
    IMEI: "35610350260****",
    MCC: "732",
    CallDuration: "0",
    SAI_CGI_ECGI_DEC: "--",
    DeviceOS: "iOS",
    LAC: "2203",
    Accesstype: "4G",
    Endtime: "2025-05-15 17:03:40",
    Transaction: "volte moc",
    Cellname: "--",
    statusforsrv: "0",
    Roamingcountry: "--",
    Apn: "--"
  },
  {
    MNC: "--",
    Roamingstatus: "No Roaming",
    Devicemodel: "IPHONE 15 PRO MAX(A3106)",
    Devicebrand: "APPLE",
    CauseDescription: "--",
    Roamingoperator: "--",
    IMSI: "73212362702****",
    Begintime: "2025-05-15 14:51:16",
    Roamingdirection: "--",
    Cell: "732123A8B7633",
    Status: "Success",
    Failsceneid: "105,200,255,255,14",
    PeerNumber: "317404****",
    CI: "A8B7633",
    Deviceswversion: "08",
    IMEI: "35610350260****",
    MCC: "--",
    CallDuration: "406000",
    SAI_CGI_ECGI_DEC: "--",
    DeviceOS: "iOS",
    LAC: "2203",
    Accesstype: "4G",
    Endtime: "2025-05-15 14:58:09",
    Transaction: "volte moc",
    Cellname: "--",
    statusforsrv: "0",
    Roamingcountry: "--",
    Apn: "--"
  },
  {
    MNC: "--",
    Roamingstatus: "No Roaming",
    Devicemodel: "IPHONE 15 PRO MAX(A3106)",
    Devicebrand: "APPLE",
    CauseDescription: "--",
    Roamingoperator: "--",
    IMSI: "73212362702****",
    Begintime: "2025-05-15 14:30:36",
    Roamingdirection: "--",
    Cell: "732123509166C",
    Status: "Success",
    Failsceneid: "105,2,255,255,14",
    PeerNumber: "318244****",
    CI: "509166C",
    Deviceswversion: "08",
    IMEI: "35610350260****",
    MCC: "--",
    CallDuration: "1199000",
    SAI_CGI_ECGI_DEC: "732-123-330006-108",
    DeviceOS: "iOS",
    LAC: "2203",
    Accesstype: "4G",
    Endtime: "2025-05-15 14:34:16",
    Transaction: "volte moc",
    Cellname: "L_PER-330006_108",
    statusforsrv: "0",
    Roamingcountry: "--",
    Apn: "--"
  },
  {
    MNC: "--",
    Roamingstatus: "No Roaming",
    Devicemodel: "IPHONE 15 PRO MAX(A3106)",
    Devicebrand: "APPLE",
    CauseDescription: "--",
    Roamingoperator: "--",
    IMSI: "73212362702****",
    Begintime: "2025-05-15 14:24:09",
    Roamingdirection: "--",
    Cell: "732123509166C",
    Status: "Success",
    Failsceneid: "105,200,255,255,14",
    PeerNumber: "318306****",
    CI: "509166C",
    Deviceswversion: "08",
    IMEI: "35610350260****",
    MCC: "--",
    CallDuration: "1200000",
    SAI_CGI_ECGI_DEC: "732-123-330006-108",
    DeviceOS: "iOS",
    LAC: "2203",
    Accesstype: "4G",
    Endtime: "2025-05-15 14:27:09",
    Transaction: "volte moc",
    Cellname: "L_PER-330006_108",
    statusforsrv: "0",
    Roamingcountry: "--",
    Apn: "--"
  }
];

export const mockSocCells: SocCellsResponse[] = [
  {
    cell_id: 176911923,
    CINUM: "L_PER-330051_051",
    Cellname: "L_PER-330051_051 - PER_GALICIA",
    Accesstype: "4G",
    Cantidad: 2,
    Total: 4
  },
  {
    cell_id: 84481644,
    CINUM: "L_PER-330006_108",
    Cellname: "L_PER-330006_108 - GALICIA PEREIRA",
    Accesstype: "4G",
    Cantidad: 2,
    Total: 4
  }
];

export const mockSocDeviceDetails: SocDeviceResponse = {
  device: {
    MSISDN: "317372****",
    IMSI: "73212362702****",
    Roaming: "Local",
    IMEI: "35610350260****",
    DeviceModel: "IPHONE 15 PRO MAX(A3106)",
    DeviceBrand: "APPLE",
    DeviceOS: "iOS",
    DeviceMode: "2G/3G/LTE/NR",
    VoLTE: "Support",
    DeviceReplaceTime: "--",
    DeviceReplace: "--",
    OSChangeTime: "--",
    OSChange: "--",
    Type: "--",
    "Customer Grade": "--",
    Prepaid: "--",
    "PRIMARY OFFERING": "--",
    CEI: "--"
  },
  events: [
    {
      Counter: "Voice Success",
      Value: "6",
      unit: "times"
    },
    {
      Counter: "Voice Failures",
      Value: "2",
      unit: "times"
    }
  ]
};

export const mockIMS: IMSResponse = {
  estado_volte: "Activo",
  valido: true,
  imsi: "732123679268604",
  card_type: "USIM",
  ue_register_at_ims: "TRUE",
  error: null
};

export const mockMaximo: MaximoResponse[] = [
  {
    Semana: 23,
    Celda: "L_PAS-420034_109",
    Servidora: "Datos",
    "Users RRC Conn (Avg)": 52.7,
    "Tph Cell DL (Mbps)": 10.9,
    "PRB DL Avail": 50,
    "PRB DL Used": 48.5,
    CQI: 6.9,
    "Banda-BW": "1900_10",
    "AC-BT": false,
    "BC-BT": true
  },
  {
    Semana: 23,
    Celda: "L_PAS-420034_002",
    Servidora: "Datos",
    "Users RRC Conn (Avg)": 94.4,
    "Tph Cell DL (Mbps)": 28.6,
    "PRB DL Avail": 75,
    "PRB DL Used": 73.5,
    CQI: 9.2,
    "Banda-BW": "AWS_15",
    "AC-BT": true,
    "BC-BT": false
  }
];
