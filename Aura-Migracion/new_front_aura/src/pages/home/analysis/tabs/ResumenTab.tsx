import { IncidentResponse, CoverageResponse, SocDeviceResponse, SocCellsResponse, SocSummaryResponse, SocDetailResponse, IMSResponse, MaximoResponse } from "./Types";

type SummaryTabProps = {
  incidentData: IncidentResponse | null;
  coverageData: CoverageResponse | null;
  socDeviceData: SocDeviceResponse;
  socCellsData: SocCellsResponse[];
  summaryData: SocSummaryResponse[];
  detailData: SocDetailResponse[];
  imsData: IMSResponse | null;
  maximoData: MaximoResponse[] | null;
};

const ResumenTab = ({
  incidentData,
  coverageData,
  socDeviceData,
  socCellsData,
  summaryData,
  imsData,
  maximoData,
}: SummaryTabProps) => {
  const acbtCeldas = Array.isArray(maximoData)
    ? maximoData.filter((x) => x?.["AC-BT"])
    : [];

  return (
    <div className="bg-white rounded-md shadow-md p-6 space-y-6 text-base">
      <h3 className="text-lg font-semibold mb-4">Resumen Consulta Plataformas</h3>

      {/* Dispositivo */}
        <div className="border rounded-md p-4 space-y-1">
          <h4 className="font-semibold mb-2">Información de Dispositivo 📱</h4>
          <p><b>Marca:</b> {socDeviceData?.device?.DeviceBrand || "N/D"}</p>
          <p><b>Modelo:</b> {socDeviceData?.device?.DeviceModel || "N/D"}</p>
          <p><b>OS:</b> {socDeviceData?.device?.DeviceOS || "N/D"}</p>
          <p><b>Modos:</b> {socDeviceData?.device?.DeviceMode || "N/D"}</p>
          <p><b>VoLTE:</b> {socDeviceData?.device?.VoLTE || "N/D"}</p>
          <p><b>Roaming:</b> {socDeviceData?.device?.Roaming || "N/D"}</p>
        </div>


      {/* Aprovisionamiento */}
        <div className="border rounded-md p-4 space-y-1">
          <h4 className="font-semibold mb-2">Aprovisionamiento 🖊️</h4>
          <p><b>IMSI:</b> {imsData?.imsi || "N/D"}</p>
          <p><b>Tipo SIM:</b> {imsData?.card_type || "N/D"}</p>
          <p><b>VoLTE Tag:</b> <span className="text-pink-600">{imsData?.estado_volte || "N/D"}</span></p>
          <p><b>Registrado IMS:</b> {imsData?.ue_register_at_ims || "N/D"}</p>
        </div>


      {/* Cobertura */}
      <div className="border rounded-md p-4 space-y-1">
        <h4 className="font-semibold mb-2">Cobertura 📊</h4>
        <p><b>LTE:</b> {coverageData?.LTE?.coverage_message || "Sin datos"}</p>
        <p><b>UMTS:</b> {coverageData?.UMTS?.coverage_message || "Sin datos"}</p>
      </div>

      {/* Celdas Voz */}
        <div className="border rounded-md p-4 space-y-1">
          <h4 className="font-semibold mb-2">Celdas Servidoras Voz 📞</h4>
          <p>{Array.isArray(socCellsData) ? socCellsData.length : 0} celdas servidoras identificadas.</p>
        </div>


      {/* Celdas Datos */}
        <div className="border rounded-md p-4 space-y-1">
          <h4 className="font-semibold mb-2">Celdas Servidoras Datos 📶</h4>
          <p>{Array.isArray(socCellsData) ? socCellsData.length : 0} celdas servidoras identificadas.</p>
        </div>


      {/* ACBT */}
        <div className="border rounded-md p-4 space-y-1">
          <h4 className="font-semibold mb-2">ACBT - Alta Carga Bajo Thp 🎧</h4>
          {acbtCeldas.length > 0 ? (
            <p>Se encontraron celdas servidoras con ACBT activo.</p>
          ) : (
            <p>No se encontraron celdas con ACBT.</p>
          )}
        </div>

      {/* Incidente */}
      <div className="border rounded-md p-4 space-y-1">
        <h4 className="font-semibold mb-2">Incidente Asociado 🚨</h4>
        {incidentData?.data ? (
          <>
            <p><b>Cliente:</b> {incidentData.data.Cliente}</p>
            <p><b>Tipificación:</b> {incidentData.data.Tipificación}</p>
            <p><b>Estado:</b> {incidentData.data.Status}</p>
          </>
        ) : (
          <p>No hay información de incidente.</p>
        )}
      </div>

      {/* Incidentes Performance */}
      <div className="border rounded-md p-4 space-y-1">
        <h4 className="font-semibold mb-2">Eventos Performance 📁</h4>
        <p>Se detectaron {Array.isArray(summaryData) ? summaryData.length : 0} eventos relacionados.</p>
      </div>

      <p className="text-xs text-gray-600 mt-4">
        * Nota: Información generada automáticamente por AURA.
      </p>
    </div>
  );
};

export default ResumenTab;
