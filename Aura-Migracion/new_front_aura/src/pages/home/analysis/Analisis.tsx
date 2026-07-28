import Card from "../../../components/ui/card/Card";
import IncidentCard from "./IncidentCard";
import NotesCard from "./NotesCard";
import ToggleConsultaEditable from "./Toggle";
import Tabs from "./tabs/Tabs";
import { useState } from "react";
import { useEffect } from "react";
//import { mockCoverage, mockSocDeviceDetails, mockSocCells, mockSocSummary, mockSocDetail, mockIMS, mockMaximo, mockIncident } from "./tabs/Types"; 
import { IncidentResponse, CoverageResponse, SocDeviceResponse, SocCellsResponse, SocDetailResponse, SocSummaryResponse, IMSResponse, MaximoResponse } from "./tabs/Types"; 
import axiosInstance from "../../../utils/axiosInstance";
import { encryptWithPublicKey } from "../../../utils/encryptor_microservices";

export const Analisis = () => {
  const [activeTab, setActiveTab] = useState("cobertura");
  const [showTabs, setShowTabs] = useState(false);
  const [incidentSearch, setIncidentSearch] = useState("");
  const [incidentData, setIncidentData] = useState<IncidentResponse | null>(null);
  const [coverageData, setCoverageData] = useState<CoverageResponse | null>(null);
  const [socDeviceData, setSocDeviceData] = useState<SocDeviceResponse | null>(null);
  const [socCellsData, setSocCellsData] = useState<SocCellsResponse[]>([]);
  const [socSummaryData, setSocSummaryData] = useState<SocSummaryResponse[]>([]);
  const [socDetailData, setSocDetailData] = useState<SocDetailResponse[]>([]);
  const [imsData, setImsData] = useState<IMSResponse | null>(null);
  const [maximoData, setMaximoData] = useState<MaximoResponse[] | null>(null);
  const [loadingIncident, setLoadingIncident] = useState(false);
  const [loadingCoverage, setLoadingCoverage] = useState(false);
  const [loadingSocVoz, setLoadingSocVoz] = useState(false);
  const [loadingSocDeviceDataVoz, setLoadingSocDeviceDataVoz] = useState(false);
  const [loadingSocSummaryVoz, setLoadingSocSummaryVoz] = useState(false);
  const [loadingSocDetailsVoz, setLoadingSocDetailsVoz] = useState(false);
  const [loadingSocDatos, setLoadingSocDatos] = useState(false);
  const [loadingSocDeviceDataDatos, setLoadingSocDeviceDataDatos] = useState(false);
  const [loadingSocSummaryDatos, setLoadingSocSummaryDatos] = useState(false);
  const [loadingSocDetailsDatos, setLoadingSocDetailsDatos] = useState(false);
  const [loadingIMS, setLoadingIMS] = useState(false);
  const [loadingMaximo, setLoadingMaximo] = useState(false);
  let cinums_voz: string[] = [];
  let cinums_datos: string[] = [];
  
  
  useEffect(() => {
    if (incidentData) {
      setLinea(incidentData.data["Línea Afectada"]);
      setLatitud(String(incidentData.data["Latitud"]));
      setLongitud(String(incidentData.data["Longitud"]));
    }
  }, [incidentData]);

  const [editable, setEditable] = useState(false);
  const [linea, setLinea] = useState("");
  const [latitud, setLatitud] = useState("");
  const [longitud, setLongitud] = useState("");

  type IconButtonProps = {
    text: string;
    onClick: () => void;
    classes?: string;
    disabled?: boolean;
  };

  const IconButton = ({ text, onClick, classes = "", disabled = false }: IconButtonProps) => {
    const defaultClasses = "bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed";
    return (
      <button
        onClick={onClick}
        className={`${defaultClasses} ${classes}`}
        disabled={disabled}
      >
        {text}
      </button>
    );
  };

//=========================================================================================================
  
  const fetchCoverageData = async (latitude: string, longitude: string) => {
    setLoadingCoverage(true);
    try {
      const formData = new FormData();
      formData.append("latitude", latitude);
      formData.append("longitude", longitude);

      const res = await axiosInstance.post("/coverage/api/process/", formData);
      setCoverageData(res.data.data);
    } catch (error) {
      console.error("Error al obtener datos de cobertura:", error);
    } finally {
      setLoadingCoverage(false);
    }
  };

  const fetchSocCellsData = async (linea: string, type: string): Promise<string[] | null> => {
     if (type == "1") {
      setLoadingSocVoz(true);
    } else {
      setLoadingSocDatos(true);
    } 
    setLoadingMaximo(true);  
    try {
      const trimmedLinea = linea.trim();
      const encryptedMsisdn = await encryptWithPublicKey(trimmedLinea);
      const encryptedtype = await encryptWithPublicKey(type);
      const res = await axiosInstance.post("/soc/api/cells/", {
        msisdn: encryptedMsisdn,
        complaint_scene: encryptedtype,
      });
      const data = res.data.data;
      const cinums = Array.isArray(data)
        ? data
            .map(item => item.CINUM) 
            .filter(cinum => cinum != null && cinum !== "")
        : [];
      if (type === "1") {
        cinums_voz = cinums;
      } else if (type === "4") {
        cinums_datos = cinums;
      }
      setSocCellsData(data);
      return cinums;
    } catch (error) {
      console.error("Error al obtener SOC Cells:", error);
      return null;
    } finally {
      if (type == "1") {
        setLoadingSocVoz(false);
      } else {
        setLoadingSocDatos(false);
      }   
    }
  };

  const fetchSocDeviceData = async (linea: string, type: string): Promise<SocDeviceResponse | null> => {
    if (type == "1") {
      setLoadingSocDeviceDataVoz(true);
    } else {
      setLoadingSocDeviceDataDatos(true);
    }   
    try {
      const trimmedLinea = linea.trim();
      const encryptedMsisdn = await encryptWithPublicKey(trimmedLinea);
      const encryptedType = await encryptWithPublicKey(type);
      const encryptedDimension = await encryptWithPublicKey("0");
      if (!encryptedMsisdn) {
        throw new Error("No se pudo encriptar la línea");
      }
      const res = await axiosInstance.post("/soc/api/device_events/", {
        msisdn: encryptedMsisdn,
        complaint_scene: encryptedType,
        complaint_dimension: encryptedDimension,
      });
      setSocDeviceData(res.data.data);
      return res.data;
    } catch (error) {
      console.error("Error al obtener SOC Device:", error);
      return null;
    } finally {
      if (type == "1") {
        setLoadingSocDeviceDataVoz(false);
      } else {
        setLoadingSocDeviceDataDatos(false);
      }   
    }
  };

  const fetchSocSummaryData = async (linea: string, type: string): Promise<SocSummaryResponse[] | null> => {
    if (type == "1") {
      setLoadingSocSummaryVoz(true);
    } else {
      setLoadingSocSummaryDatos(true);
    } 
    try {
      const trimmedLinea = linea.trim();
      const encryptedMsisdn = await encryptWithPublicKey(trimmedLinea);
      const encryptedType = await encryptWithPublicKey(type);
      //const encryptedDimension = await encryptWithPublicKey("0");
      if (!encryptedMsisdn) {
        throw new Error("No se pudo encriptar la línea");
      }

      const res = await axiosInstance.post("/soc/api/summary/", {
        msisdn: encryptedMsisdn,
        complaint_scene: encryptedType
      });

      setSocSummaryData(res.data.data);
      return res.data;
    } catch (error) {
      console.error("Error al obtener SOC Summary:", error);
      return null;
    } finally {
      if (type == "1") {
        setLoadingSocSummaryVoz(false);
      } else {
        setLoadingSocSummaryDatos(false);
      }   
    }
  };

  const fetchSocDetailData = async (linea: string, type: string): Promise<SocDetailResponse[] | null> => {
    if (type == "1") {
      setLoadingSocDetailsVoz(true);
    } else {
      setLoadingSocDetailsDatos(true);
    } 
    try {
      const trimmedLinea = linea.trim();
      const encryptedMsisdn = await encryptWithPublicKey(trimmedLinea);
      const encryptedType = await encryptWithPublicKey(type);
      if (!encryptedMsisdn) {
        throw new Error("No se pudo encriptar la línea");
      }
      const res = await axiosInstance.post("/soc/api/details/", {
        msisdn: encryptedMsisdn,
        complaint_scene: encryptedType
      });

      setSocDetailData(res.data.data);
      return res.data;
    } catch (error) {
      console.error("Error al obtener SOC Details:", error);
      return null;
    } finally {
      if (type == "1") {
        setLoadingSocDetailsVoz(false);
      } else {
        setLoadingSocDetailsDatos(false);
      }   
    }
  };

  const fetchIMSData = async (linea: string): Promise<IMSResponse | null> => {
    setLoadingIMS(true);
    try {
      const trimmedLinea = linea.trim();
      const encryptedLine = await encryptWithPublicKey(trimmedLinea);
      const res = await axiosInstance.post("/ims/api/summary/", {
        cel_number: encryptedLine
      });
      setImsData(res.data.data);
    } catch (error) {
      console.error("Error al obtener IMS Data:", error);
      return null;
    } finally {
      setLoadingIMS(false);
    }
  };

  const fetchMaximoData = async (cinums_voz: string[], cinums_datos: string[]): Promise<MaximoResponse[] | null> => {
    setLoadingMaximo(true);
    try {
      const payload = {
        cinums_voz,
        cinums_datos
      };
      const res = await axiosInstance.post("/maximo/api/acbt/", payload);
      setMaximoData(res.data.data);
      return null
    } catch (error) {
      console.error("Error al obtener datos de Maximo:", error);
      return null;
    } finally {
      setLoadingMaximo(false);
    }
  };

//=========================================================================================================
  
  const handleBuscarIncidente = async () => {
    if (incidentSearch.trim() !== "") {
      setLoadingIncident(true);
      try {
        const encryptedIncident = await encryptWithPublicKey(incidentSearch.trim());
        if (!encryptedIncident) {
          throw new Error("No se pudo encriptar el código del incidente");
        }
        const res = await axiosInstance.post("/remedy/api/incident/summary/", {
          incident: encryptedIncident
        });
        if (res.data && res.data.data) {
          setIncidentData(res.data.data);
        } else {
          console.warn("La respuesta no tiene datos válidos");
          setIncidentData(null);
        }
      } catch (error) {
        console.error("Error al buscar el incidente:", error);
        setIncidentData(null);
      } finally {
        setLoadingIncident(false);
      }
    }
  };

  const handleConsultarInformacion = async () => {
    setShowTabs(true);
    const hasLatLong = latitud.trim() !== "" && longitud.trim() !== "";
    const hasLinea = linea.trim() !== "";

    if (hasLatLong) {
      setActiveTab("cobertura");
      await fetchCoverageData(latitud, longitud);
    } else {
      setCoverageData(null);
    }
    if (hasLinea) {
      await Promise.all([
        fetchSocDeviceData(linea, "1"),
        fetchSocCellsData(linea, "1"), 
        fetchSocSummaryData(linea, "1"),
        fetchSocDetailData(linea, "1"),
        fetchIMSData(linea),
        fetchSocDeviceData(linea, "4"),
        fetchSocCellsData(linea, "4"), 
        fetchSocSummaryData(linea, "4"),
        fetchSocDetailData(linea, "4"),
      ]);
      if (!hasLatLong) {
        setActiveTab("socvoz");
      }
      fetchMaximoData(cinums_voz, cinums_datos);
    } else {
      setMaximoData(null);
    }
  };

  return (
    <Card>
      <div className="scale-90 origin-top-left px-3 py-4 space-y-4 max-w-5xl mx-auto p-6 text-gray-700">
        {/* Filtros */}
        <div className="flex flex-wrap gap-4 items-center justify-between">
          <div>
            <p className="mb-2 text-sm">Buscar Incidente</p>
            <div className="flex">
              <input
                className="border px-4 py-2 rounded-l-md w-60"
                placeholder="INC00000XXXXXXXX"
                value={incidentSearch}
                onChange={(e) => setIncidentSearch(e.target.value)}
              />
              <button
                onClick={handleBuscarIncidente}
                className="bg-blue-500 hover:bg-blue-600 text-white px-3 rounded-r-md"
              >
                🔍
              </button>
            </div>
          </div>
        </div>

        {/* Información Incidente */}
        <div className="flex flex-wrap gap-4 min-h-[10px]">
          {loadingIncident ? (
              <div className="w-full flex justify-center items-center py-10">
                <div className="w-10 h-10 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
              </div>
            ) : (
            <>
              <div className="bg-white rounded-md p-6 w-full md:w-[48%]">
                {incidentData && <IncidentCard incidentData={incidentData} />}
              </div>
              <div className="bg-white rounded-md p-6 w-full md:w-[48%]">
                {incidentData && <NotesCard incidentData={incidentData} />}
              </div>
            </>
          )}
        </div>

        {/* Toggle Consulta */}
        <ToggleConsultaEditable
          editable={editable}
          setEditable={setEditable}
          linea={linea}
          setLinea={setLinea}
          latitud={latitud}
          setLatitud={setLatitud}
          longitud={longitud}
          setLongitud={setLongitud}
        />

        <div className="h-2"></div>

        {/* Botón */}
        <div className="flex items-center">
          <IconButton
            text="Consultar Información"
            onClick={handleConsultarInformacion}
            disabled={loadingIncident}
          />
        </div>

        <div className="h-2"></div>


        {/* Tabs */}
        {showTabs && (
          <Tabs
            activeTab={activeTab}
            setActiveTab={setActiveTab}
            incidentData={incidentData}
            coverageData={coverageData}
            socDeviceData={socDeviceData}
            socCellsData={socCellsData}
            socSummaryData={socSummaryData}
            socDetailData={socDetailData}
            imsData={imsData}
            socDatosData={null}
            maximoData={maximoData}
            loadingCoverage={loadingCoverage}

            loadingSocVoz={loadingSocVoz}
            loadingSocDeviceDataVoz ={loadingSocDeviceDataVoz}
            loadingSocSummaryVoz ={loadingSocSummaryVoz}
            loadingSocDetailsVoz ={loadingSocDetailsVoz}
            
            loadingSocDatos={loadingSocDatos}
            loadingSocDeviceDataDatos ={loadingSocDeviceDataDatos}
            loadingSocSummaryDatos ={loadingSocSummaryDatos}
            loadingSocDetailsDatos ={loadingSocDetailsDatos}

            loadingMaximo={loadingMaximo}
            loadingIMS={loadingIMS}
          />
        )}
      </div>
    </Card>
  );
};
