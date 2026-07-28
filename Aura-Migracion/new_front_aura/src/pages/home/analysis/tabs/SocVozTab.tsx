import { hasPermission } from "../../../../utils/permissions";
import useRole from "../../../../hooks/useRole";
import { useState } from "react";
import { SocDeviceResponse, SocCellsResponse, SocSummaryResponse, SocDetailResponse, IMSResponse, } from "./Types";
import * as XLSX from "xlsx";

type SocVozTabProps = {
  socDeviceData: SocDeviceResponse;
  socCellsData: SocCellsResponse[];
  summaryData: SocSummaryResponse[];
  detailData: SocDetailResponse[];
  imsData: IMSResponse;
};

const SocVozTab = ({ socDeviceData, socCellsData, summaryData, detailData, imsData }: SocVozTabProps) => {
  const { role } = useRole();
  const canSeeDevice = hasPermission(role, "socDatosDispositivo");
  const canSeeCells = hasPermission(role, "socDatosCeldasServ");
  const canSeeIMS = hasPermission(role, "socVozAplicacion");
  const canSeeFullDetail = hasPermission(role, "socDatosVerDetalle");
  const [showFullDetail, setShowFullDetail] = useState(false);
  const [showAllCeldasVoz, setShowAllCeldasVoz] = useState(false);
  const MAX_VISIBLE_CELLS = 5;

  const exportToExcel = () => {
    const data = detailData.map(({ MNC, Roamingstatus, Devicemodel, Devicebrand, CauseDescription, Roamingoperator, IMSI, Begintime, Roamingdirection, Cell }) => ({
      MNC, Roamingstatus, Devicemodel, Devicebrand, CauseDescription, Roamingoperator, IMSI, Begintime, Roamingdirection, Cell
    }));
    const worksheet = XLSX.utils.json_to_sheet(data);
    const workbook = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(workbook, worksheet, "Detalle SOC Voz");
    XLSX.writeFile(workbook, "Detalle_SOC_Voz.xlsx");
  };

  return (
  <div className="bg-white rounded-md shadow-md p-6 space-y-6">
    {/* Primera fila de 3 tarjetas */}
    <div className="flex flex-wrap gap-4 mb-4">
      {/* Dispositivo */}
      {canSeeDevice && (
        <div className="bg-white rounded-md shadow-md p-4 w-full md:w-[32%] space-y-1 text-base">
          <h4 className="font-semibold mb-2 text-center">Dispositivo</h4>
          <p><b>Marca Dispositivo:</b> {socDeviceData?.device?.DeviceBrand || "N/D"}</p>
          <p><b>Modelo Dispositivo:</b> {socDeviceData?.device?.DeviceModel || "N/D"}</p>
          <p><b>OS Dispositivo:</b> {socDeviceData?.device?.DeviceOS || "N/D"}</p>
          <p><b>Modos Soportados:</b> {socDeviceData?.device?.DeviceMode || "N/D"}</p>
          <p><b>Soporte VoLTE:</b> {socDeviceData?.device?.VoLTE ?? "N/D"}</p>
          <p><b>Roaming:</b> {socDeviceData?.device?.Roaming ?? "N/D"}</p>
        </div>
        )
      }

      {/* Celdas Servidoras Voz */}
      {canSeeCells && (
        <div className="bg-white rounded-md shadow-md p-4 w-full md:w-[32%] space-y-1 text-base">
          <h4 className="font-semibold mb-2 text-center">Celdas Servidoras de Voz</h4>
          {Array.isArray(socCellsData) && socCellsData.length > 0 ? (
            <>
              <ol className="list-decimal ml-4 space-y-1">
                {(showAllCeldasVoz ? socCellsData : socCellsData.slice(0, MAX_VISIBLE_CELLS)).map((cell, idx) => (
                  <li key={cell?.cell_id || idx}>
                    <span className={idx === 0 ? "text-pink-600 font-semibold" : ""}>
                      {cell?.CINUM || "N/A"} - {cell?.Cellname?.split(" - ")[1] || "N/A"} ({cell?.Cantidad ?? "?"}/{cell?.Total ?? "?"})
                    </span>
                  </li>
                ))}
              </ol>
              {socCellsData.length > MAX_VISIBLE_CELLS && (
                <button
                  onClick={() => setShowAllCeldasVoz(!showAllCeldasVoz)}
                  className="mt-2 text-sm text-blue-600 hover:underline"
                >
                  {showAllCeldasVoz ? "Ver menos" : "Ver más"}
                </button>
              )}
            </>
          ) : (
            <p>No hay datos de celdas disponibles.</p>
          )}
        </div>
      )}

      {/* Aprovisionamiento */}
      {canSeeIMS && (
        <div className="bg-white rounded-md shadow-md p-4 w-full md:w-[32%] space-y-1 text-base">
          <h4 className="font-semibold mb-2 text-center">Aprovisionamiento</h4>
          <p><b>IMSI:</b> {imsData?.imsi || "N/D"}</p>
          <p><b>Tipo SIM:</b> <span className="text-pink-600">{imsData?.card_type || "N/D"}</span></p>
          <p><b>VoLTE Tag:</b> <span className="text-pink-600">{imsData?.estado_volte || "N/D"}</span></p>
          <p><b>Registrado en IMS:</b> {imsData?.ue_register_at_ims ?? "N/D"}</p>
        </div>
      )
    }
    </div>

    {/* Eventos de Voz */}
    <div className="border rounded-md p-4">
      <h4 className="font-semibold mb-2">Resumen Eventos Voz 🎤</h4>
      {Array.isArray(socDeviceData?.events) && socDeviceData.events.length > 0 ? (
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
                <td className="p-2">{e?.Counter || "N/D"}</td>
                <td className="p-2">{e?.Value ?? "N/D"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p>No hay eventos de voz disponibles.</p>
      )}
    </div>

    {/* Fallas */}
    <div className="border rounded-md p-4">
      <h4 className="font-semibold mb-2">Detalle Fallas 📁</h4>
      {Array.isArray(summaryData) && summaryData.length > 0 ? (
        <>
          <table className="w-full text-sm text-left border">
            <thead className="bg-gray-100">
              <tr><th>Última Falla</th><th>Fallas</th><th>Causa</th></tr>
            </thead>
            <tbody>
              {summaryData.map((s, idx) => (
                <tr key={idx}>
                  <td className="p-2">{s?.Lasthappentime || "N/D"}</td>
                  <td className="p-2">{s?.FaultTimes ?? "N/D"}</td>
                  <td className="p-2">{s?.Causedescription || "N/D"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {!showFullDetail && canSeeFullDetail && (
            <button onClick={() => setShowFullDetail(true)} className="text-blue-500 text-sm mt-2">
              Ver detalle completo
            </button>
          )}
        </>
      ) : (
        <p>No hay datos de fallas disponibles.</p>
      )}
    </div>

    {/* Detalle Completo */}
    {showFullDetail && canSeeFullDetail && (
      <div className="border rounded-md p-4">
        <h4 className="font-semibold mb-2">Detalle Completo Eventos Voz</h4>
          <button onClick={exportToExcel} className="border text-sm px-3 py-1 mb-3 rounded-md">Exportar Excel</button>
          {Array.isArray(detailData) && detailData.length > 0 ? (
            <table className="w-full text-sm text-left border mb-3">
              <thead className="bg-gray-100">
                <tr>
                  <th>MNC</th><th>Roaming</th><th>Modelo</th><th>Marca</th><th>Causa</th><th>IMSI</th>
                </tr>
              </thead>
              <tbody>
                {detailData.map((d, idx) => (
                  <tr key={idx}>
                    <td className="p-2">{d?.MNC || "N/D"}</td>
                    <td className="p-2">{d?.Roamingstatus || "N/D"}</td>
                    <td className="p-2">{d?.Devicemodel || "N/D"}</td>
                    <td className="p-2">{d?.Devicebrand || "N/D"}</td>
                    <td className="p-2">{d?.CauseDescription || "N/D"}</td>
                    <td className="p-2">{d?.IMSI || "N/D"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p>No hay detalles completos disponibles.</p>
          )}
          <button onClick={() => setShowFullDetail(false)} className="text-blue-500 text-sm">Ocultar detalle</button>
        </div>
      )
    }
  </div>
);

};

export default SocVozTab;
