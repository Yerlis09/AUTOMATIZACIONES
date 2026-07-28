import { useState } from 'react';
import classNames from 'classnames';
import React from 'react';
import Card from "../../../components/ui/card/Card";
//import axiosInstance from "../../../utils/axiosInstance";
import * as XLSX from 'xlsx';

const techOptions = [
  { label: 'UMTS', value: 'UMTS' },
  { label: 'LTE', value: 'LTE' },
  { label: 'LTE Despliegue 2025', value: 'UNIRED' },
  { label: 'NR', value: 'NR', badge: 'New' },
];

export interface ExcelRow {
  Ubicación: string;
  Latitud: number;
  Longitud: number;
}

export type CoverageResult = {
  key: string;
  latitude: number;
  longitude: number;

  NR_coverage?: string;
  NR_signal_level?: string;
  NR_site_code?: string;
  NR_site_name?: string;
  NR_site_distance?: number;

  UNIRED_coverage?: string;
  UNIRED_signal_level?: string;
  UNIRED_site_code?: string;
  UNIRED_site_name?: string;
  UNIRED_site_distance?: number;
  UNIRED_deployment_month?: string;

  LTE_coverage?: string;
  LTE_signal_level?: string;
  LTE_site_code?: string;
  LTE_site_name?: string;
  LTE_site_distance?: number;

  UMTS_coverage?: string;
  UMTS_signal_level?: string;
  UMTS_site_code?: string;
  UMTS_site_name?: string;
  UMTS_site_distance?: number;
};

const mockResponse: CoverageResult[] = [
  {
    key: 'item1',
    latitude: 4.62683,
    longitude: -74.1378,
    NR_coverage: 'Regular',
    NR_signal_level: '-110 <= RSRP(dBm) < -100',
    NR_site_code: 'MNB_TBOG_710299',
    NR_site_name: 'MUNDO AVENTURA',
    NR_site_distance: 0,
    UNIRED_coverage: 'Excelente',
    UNIRED_signal_level: 'RSRP(dBm) >= -90',
    UNIRED_site_code: 'BOG-002196',
    UNIRED_site_name: 'BOGOTA, D.C., BOGOTA, D.C.',
    UNIRED_site_distance: 0.24,
    UNIRED_deployment_month: 'mar-25',
    LTE_coverage: 'Excelente',
    LTE_signal_level: 'RSRP(dBm) >= -90',
    LTE_site_code: 'MLB_TBOG_510299',
    LTE_site_name: 'MUNDO AVENTURA',
    LTE_site_distance: 0,
    UMTS_coverage: 'Excelente',
    UMTS_signal_level: 'RSCP(dBm) >= -85',
    UMTS_site_code: 'UB299',
    UMTS_site_name: 'MUNDO AVENTURA',
    UMTS_site_distance: 0,
  },
  {
    key: 'item2',
    latitude: 6.2443,
    longitude: -75.5735,
    NR_coverage: 'Sin cobertura',
    NR_signal_level: '',
    NR_site_code: '',
    NR_site_name: '',
    NR_site_distance: undefined,
    UNIRED_coverage: 'Excelente',
    UNIRED_signal_level: 'RSRP(dBm) >= -90',
    UNIRED_site_code: 'MED-180284',
    UNIRED_site_name: 'ANTIOQUIA, MEDELLIN',
    UNIRED_site_distance: 133.35,
    UNIRED_deployment_month: 'sep-25',
    LTE_coverage: 'Excelente',
    LTE_signal_level: 'RSRP(dBm) >= -90',
    LTE_site_code: 'L_MED-180017',
    LTE_site_name: 'MED0134 - ALPUJARRA',
    LTE_site_distance: 54.07,
    UMTS_coverage: 'Excelente',
    UMTS_signal_level: 'RSCP(dBm) >= -85',
    UMTS_site_code: 'UD054',
    UMTS_site_name: 'PALACIO DE EXPOSICIONES',
    UMTS_site_distance: 284.13,
  },
];

export const Cobertura = () => {
  const [selected, setSelected] = useState<string[]>(['LTE']);
  const [file, setFile] = useState<File | null>(null);
  const [responseData, setResponseData] = useState<CoverageResult[] | null>(null);
  //const [previewData, setPreviewData] = useState<ExcelRow[] | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const toggle = (val: string) => {
    setSelected((prev) =>
      prev.includes(val) ? prev.filter((v) => v !== val) : [...prev, val]
    );
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setIsLoading(true);

      const reader = new FileReader();
      reader.onload = (event) => {
        const data = new Uint8Array(event.target?.result as ArrayBuffer);
        const workbook = XLSX.read(data, { type: 'array' });
        const firstSheetName = workbook.SheetNames[0];
        const worksheet = workbook.Sheets[firstSheetName];

        const jsonData = XLSX.utils.sheet_to_json<ExcelRow>(worksheet, { defval: '' });

        const hasInvalidRows = jsonData.some(
          (row) =>
            !row.Ubicación ||
            typeof row.Latitud !== 'number' ||
            typeof row.Longitud !== 'number'
        );

        if (hasInvalidRows) {
          alert('El archivo contiene filas con datos incompletos o no numéricos.');
        }

        setIsLoading(false);
      };
      reader.readAsArrayBuffer(selectedFile);
    }
  };

  const handleSubmit = async () => {
    if (!file || selected.length === 0) {
      alert('Selecciona al menos un archivo y una tecnología.');
      return;
    }
    setIsLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      selected.forEach((tech) => formData.append('tech_list', tech)); // envía múltiples tech_list[]
      
      /*const res = await axiosInstance.post('/coverage/api/process/', {
        method: 'POST',
        body: formData,
      });

      if (!res) {
        throw new Error('Error en la respuesta del servidor.');
      }*/
      //const data = await res.json();
      setResponseData(mockResponse);
    } catch (error) {
      console.error('Error en consulta:', error);
      alert('Ocurrió un error al procesar la solicitud.');
    } finally {
      setIsLoading(false);
    }
  };


  const handleDownloadResults = () => {
    if (!responseData || responseData.length === 0) return;

    // Reorganiza y limpia los datos para exportar
    const exportData = responseData.map(item => {
      const base = {
        Latitud: item.latitude,
        Longitud: item.longitude,
      };

      selected.forEach(tech => {
        base[`${tech}_Cobertura`] = item[`${tech}_coverage`] || '-';
        base[`${tech}_NivelSeñal`] = item[`${tech}_signal_level`] || '-';
        base[`${tech}_CódigoSitio`] = item[`${tech}_site_code`] || '-';
        base[`${tech}_NombreSitio`] = item[`${tech}_site_name`] || '-';
        base[`${tech}_Distancia`] = item[`${tech}_site_distance`] || '-';
      });

      return base;
    });

    const worksheet = XLSX.utils.json_to_sheet(exportData);
    const workbook = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(workbook, worksheet, 'Cobertura');

    XLSX.writeFile(workbook, 'resultado_cobertura.xlsx');
  };

  return (
  <Card> 
    <div className="scale-90 origin-top-left px-3 py-4 space-y-4 max-w-5xl mx-auto p-6 text-gray-700">
      {/*<h1 className="text-2xl font-semibold mb-4">Consulta de cobertura móvil</h1>*/}
      <p className="mb-4">Esta herramienta te permite conocer la cobertura de nuestro servicio móvil para las tecnologías 3G, 4G y 5G a nivel nacional. Puedes consultar diferentes ubicaciones a partir de un archivo con las coordenadas latitud y longitud en formato decimal (ej. 6.24436,-75.66361) de cada punto. Sigue estos pasos:</p>

      <ul className="list-disc pl-5 mb-6">
        <li className="mb-3">
          Puedes descargar el archivo template y llenarlo con las coordenadas que quieres consultar.
        </li>
        <a
          href="/template.xlsx"
          download
          className="inline-block mt-2 bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition"
        >
          Descargar Template
        </a>
      </ul>

      <div className="h-2"></div>
      
      <ul className="list-disc pl-5 mb-6">
        <li className="mb-3">Selecciona las tecnologías para las cuales deseas conocer la cobertura:</li>
      </ul>

      <div className="flex flex-wrap gap-4 mb-8">
        {techOptions.map(({ label, value, badge }) => {
          const isActive = selected.includes(value);
          return (
            <label
              key={value}
              className={classNames(
                'flex items-center gap-2 border px-3 py-2 rounded-md cursor-pointer transition-all',
                isActive ? 'bg-green-100 border-green-500' : 'border-gray-300'
              )}
            >
              <input
                type="checkbox"
                checked={isActive}
                onChange={() => toggle(value)}
                className="hidden"
              />
              <div className="flex items-center gap-2">
                <span>{label}</span>
                {badge && (
                  <span className="ml-1 bg-red-500 text-white text-xs px-2 rounded-full">
                    {badge}
                  </span>
                )}
              </div>
            </label>
          );
        })}
      </div>

      <ul className="list-disc pl-5 mb-4">
        <li>Sube el archivo a la plataforma, arrastrando el archivo o haciendo clic en el siguiente recuadro. Espera unos segundos mientras procesamos tu información.</li>
      </ul>

      <div className="border border-dashed border-gray-400 p-6 text-center rounded-md text-gray-500 mb-4">
        <input type="file" accept=".xlsx" onChange={handleFileChange} />
      </div>

      {isLoading && (
        <div className="flex items-center justify-center mt-4">
          <div className="animate-spin rounded-full h-6 w-6 border-t-2 border-b-2 border-blue-500"></div>
          <span className="ml-2 text-blue-600">Procesando datos...</span>
        </div>
      )}

      <button
        onClick={handleSubmit}
        className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
        disabled={isLoading}
      >
        {isLoading ? 'Consultando...' : 'Consultar Cobertura'}
      </button>

      {responseData && (
        <div className="mt-6">
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-xl font-semibold">Resultado:</h2>
            <button
              onClick={handleDownloadResults}
              className="bg-blue-600 text-white px-4 py-1 rounded hover:bg-blue-700 text-sm"
            >
              Descargar Excel
            </button>
          </div>

          <div className="mt-8 overflow-x-auto">
            <h2 className="text-xl font-semibold mb-4">Resultados de cobertura</h2>
            <table className="min-w-full bg-white border">
              <thead>
                <tr className="bg-gray-100 text-sm text-left">
                  <th className="px-4 py-2 border">Latitud</th>
                  <th className="px-4 py-2 border">Longitud</th>
                  {selected.map((tech) => (
                    <th key={tech} colSpan={5} className="px-4 py-2 border text-center">
                      {tech}
                    </th>
                  ))}
                </tr>
                <tr className="bg-gray-50 text-xs">
                  <th colSpan={2}></th>
                  {selected.map((tech) => (
                    <React.Fragment key={tech}>
                      <th className="px-2 py-1 border">Cobertura</th>
                      <th className="px-2 py-1 border">Nivel Señal</th>
                      <th className="px-2 py-1 border">Código Sitio</th>
                      <th className="px-2 py-1 border">Nombre Sitio</th>
                      <th className="px-2 py-1 border">Distancia</th>
                    </React.Fragment>
                  ))}
                </tr>
              </thead>
              <tbody>
                {responseData.map((item) => (
                  <tr key={item.key} className="text-sm">
                    <td className="px-4 py-2 border">{item.latitude}</td>
                    <td className="px-4 py-2 border">{item.longitude}</td>
                    {selected.map((tech) => (
                      <React.Fragment key={`${item.key}-${tech}`}>
                        <td className="px-2 py-2 border">{item[`${tech}_coverage`] ?? '-'}</td>
                        <td className="px-2 py-2 border">{item[`${tech}_signal_level`] ?? '-'}</td>
                        <td className="px-2 py-2 border">{item[`${tech}_site_code`] ?? '-'}</td>
                        <td className="px-2 py-2 border">{item[`${tech}_site_name`] ?? '-'}</td>
                        <td className="px-2 py-2 border">{item[`${tech}_site_distance`] ?? '-'}</td>
                      </React.Fragment>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-6 p-4 bg-blue-100 border border-blue-300 text-blue-800 text-sm rounded-md">
            * La información de cobertura es una aproximación a la realidad ya que corresponde a una simulación teórica del nivel de señal que se podría tener en exteriores y que también podría variar dependiendo de la zona, tráfico, topología del terreno. Los niveles de potencia dependerán adicionalmente de las características propias del terminal.
          </div>
        </div>
      )}
      <div className="h-16" />
    </div>
  </Card>
  );
};
