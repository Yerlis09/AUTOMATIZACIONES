//import useRole from "../../../../hooks/useRole";
import { MaximoResponse } from "./Types";

type maximoTabProps = {
  maximoData: MaximoResponse[] | null;
};

const MaximoTab = ({ maximoData }: maximoTabProps) => {
  //const { role } = useRole();
  const acbtCeldas = Array.isArray(maximoData)
    ? maximoData.filter((celda: MaximoResponse) => celda?.["AC-BT"])
    : [];

  return (
    <div className="bg-white rounded-md shadow-md p-6 space-y-4 text-base">
      <h3 className="text-lg font-semibold mb-4">ACBT - Máximo</h3>

      {acbtCeldas.length > 0 ? (
        <div className="space-y-4">
          {acbtCeldas.map((celda, index) => (
            <div key={index} className="border rounded-md p-4">
              <p><b>Celda:</b> {celda?.Celda || "N/D"}</p>
              <p><b>Semana:</b> {celda?.Semana || "N/D"}</p>
              <p><b>Usuarios promedio:</b> {celda?.["Users RRC Conn (Avg)"] ?? "N/D"}</p>
              <p><b>Tph DL (Mbps):</b> {celda?.["Tph Cell DL (Mbps)"] ?? "N/D"}</p>
              <p><b>PRB DL Usado:</b> {celda?.["PRB DL Used"] ?? "N/D"} / {celda?.["PRB DL Avail"] ?? "N/D"}</p>
              <p><b>CQI:</b> {celda?.CQI ?? "N/D"}</p>
              <p><b>Banda-BW:</b> {celda?.["Banda-BW"] || "N/D"}</p>
            </div>
          ))}
        </div>
      ) : (
        <p className="text-sm text-gray-600">No hay celdas servidoras para consultar.</p>
      )}
    </div>
  );
};

export default MaximoTab;
