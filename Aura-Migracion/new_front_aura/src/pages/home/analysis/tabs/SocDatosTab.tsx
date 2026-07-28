import { hasPermission } from "../../../../utils/permissions";
import useRole from "../../../../hooks/useRole";
import { useState } from "react";
import { SocDeviceResponse, SocCellsResponse, SocSummaryResponse, SocDetailResponse } from "./Types";
import * as XLSX from "xlsx";

type SocDatosTabProps = {
  socDeviceData: SocDeviceResponse;
  socCellsData: SocCellsResponse[];
  summaryData: SocSummaryResponse[];
  detailData: SocDetailResponse[];
};

const SocDatosTab = ({ socDeviceData, socCellsData, summaryData, detailData }: SocDatosTabProps) => {
  const { role } = useRole();
  const canSeeDevice = hasPermission(role, "socDatosDispositivo");
  const canSeeCells = hasPermission(role, "socDatosCeldasServ");
  const canSeeFullDetail = hasPermission(role, "socDatosVerDetalle");
  const [showFullDetail, setShowFullDetail] = useState(false);
  const [showAllCeldasDatos, setShowAllCeldasDatos] = useState(false);
  const MAX_VISIBLE_CELLS = 5;

  const exportToExcel = () => {
    const data = detailData.map(({ MNC, Roamingstatus, Devicemodel, Devicebrand, CauseDescription, Roamingoperator, Begintime, Roamingdirection, Cell }) => ({
      MNC, Roamingstatus, Devicemodel, Devicebrand, CauseDescription, Roamingoperator, Begintime, Roamingdirection, Cell
    }));
    const worksheet = XLSX.utils.json_to_sheet(data);
    const workbook = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(workbook, worksheet, "Detalle SOC Datos");
    XLSX.writeFile(workbook, "Detalle_SOC_Datos.xlsx");
  };

  return (
    <div className="bg-white rounded-md shadow-md p-6 space-y-6">
      {/* Primera fila de 3 tarjetas */}
      <div className="flex flex-wrap gap-4 mb-4">
        {/* Dispositivo */}
        {canSeeDevice && socDeviceData?.device && (
          <div className="bg-white rounded-md shadow-md p-4 w-full md:w-[32%] space-y-1 text-base">
            <h4 className="font-semibold mb-2 text-center">Dispositivo</h4>
            <p><b>Marca Dispositivo:</b> {socDeviceData.device?.DeviceBrand || "N/A"}</p>
            <p><b>Modelo Dispositivo:</b> {socDeviceData.device?.DeviceModel || "N/A"}</p>
            <p><b>OS Dispositivo:</b> {socDeviceData.device?.DeviceOS || "N/A"}</p>
            <p><b>Modos Soportados:</b> {socDeviceData.device?.DeviceMode || "N/A"}</p>
            <p><b>Soporte VoLTE:</b> {socDeviceData.device?.VoLTE ?? "N/A"}</p>
            <p><b>Roaming:</b> {socDeviceData.device?.Roaming ?? "N/A"}</p>
          </div>
        )}

        {/* Celdas Servidoras Datos */}
        {canSeeCells && Array.isArray(socCellsData) && socCellsData.length > 0 && (
          <div className="bg-white rounded-md shadow-md p-4 w-full md:w-[32%] space-y-1 text-base">
            <h4 className="font-semibold mb-2 text-center">Celdas Servidoras de Datos</h4>
            <>
              <ol className="list-decimal ml-4 space-y-1">
                {(showAllCeldasDatos ? socCellsData : socCellsData.slice(0, MAX_VISIBLE_CELLS)).map((cell, idx) => (
                  <li key={cell?.cell_id || idx}>
                    <span className={idx === 0 ? "text-pink-600 font-semibold" : ""}>
                      {cell?.CINUM || "N/A"} - {cell?.Cellname?.split(" - ")[1] || "N/A"} ({cell?.Cantidad ?? 0}/{cell?.Total ?? 0})
                    </span>
                  </li>
                ))}
              </ol>
              {socCellsData.length > MAX_VISIBLE_CELLS && (
                <button
                  onClick={() => setShowAllCeldasDatos(!showAllCeldasDatos)}
                  className="mt-2 text-sm text-blue-600 hover:underline"
                >
                  {showAllCeldasDatos ? "Ver menos" : "Ver más"}
                </button>
              )}
            </>
          </div>
        )}
      </div>

      {/* Eventos de Datos */}
      {Array.isArray(socDeviceData?.events) && (
        <div className="border rounded-md p-4">
          <h4 className="font-semibold mb-2">Resumen Eventos Datos 🎤</h4>
          <table className="w-full text-sm text-left border">
            <thead className="bg-gray-100">
              <tr>
                <th className="p-2">Evento</th>
                <th className="p-2">Cantidad</th>
              </tr>
            </thead>
            <tbody>
              {socDeviceData.events.map((e, idx) => (
                <tr key={idx}>
                  <td className="p-2">{e?.Counter || "N/A"}</td>
                  <td className="p-2">{e?.Value ?? 0}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Fallas */}
      {Array.isArray(summaryData) && (
        <div className="border rounded-md p-4">
          <h4 className="font-semibold mb-2">Detalle Fallas 📁</h4>
          <table className="w-full text-sm text-left border">
            <thead className="bg-gray-100">
              <tr>
                <th>Última Falla</th>
                <th>Fallas</th>
                <th>Causa</th>
              </tr>
            </thead>
            <tbody>
              {summaryData.map((s, idx) => (
                <tr key={idx}>
                  <td className="p-2">{s?.Lasthappentime || "N/A"}</td>
                  <td className="p-2">{s?.FaultTimes ?? 0}</td>
                  <td className="p-2">{s?.Causedescription || "N/A"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {!showFullDetail && canSeeFullDetail && (
            <button
              onClick={() => setShowFullDetail(true)}
              className="text-blue-500 text-sm mt-2"
            >
              Ver detalle completo
            </button>
          )}
        </div>
      )}

      {/* Detalle Completo */}
      {showFullDetail && canSeeFullDetail && Array.isArray(detailData) && (
        <div className="border rounded-md p-4">
          <h4 className="font-semibold mb-2">Detalle Completo Eventos Datos</h4>
          <button
            onClick={exportToExcel}
            className="border text-sm px-3 py-1 mb-3 rounded-md"
          >
            Exportar Excel
          </button>
          <table className="w-full text-sm text-left border mb-3">
            <thead className="bg-gray-100">
              <tr>
                <th>MNC</th>
                <th>Roaming</th>
                <th>Modelo</th>
                <th>Marca</th>
                <th>Causa</th>
              </tr>
            </thead>
            <tbody>
              {detailData.map((d, idx) => (
                <tr key={idx}>
                  <td className="p-2">{d?.MNC || "N/A"}</td>
                  <td className="p-2">{d?.Roamingstatus || "N/A"}</td>
                  <td className="p-2">{d?.Devicemodel || "N/A"}</td>
                  <td className="p-2">{d?.Devicebrand || "N/A"}</td>
                  <td className="p-2">{d?.CauseDescription || "N/A"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <button
            onClick={() => setShowFullDetail(false)}
            className="text-blue-500 text-sm"
          >
            Ocultar detalle
          </button>
        </div>
      )}
    </div>
  );

};

export default SocDatosTab;
