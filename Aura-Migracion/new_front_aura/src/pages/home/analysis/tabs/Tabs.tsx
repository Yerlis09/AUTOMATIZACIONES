import useRole from "../../../../hooks/useRole";
import CoberturaTab from "./CoberturaTab";
import SocVozTab from "./SocVozTab";
import SocDatosTab from "./SocDatosTab";
import MaximoTab from "./MaximoTab";
import ResumenTab from "./ResumenTab";
import { IncidentResponse, CoverageResponse, SocDeviceResponse, SocCellsResponse, SocSummaryResponse, SocDetailResponse, IMSResponse, MaximoResponse } from "./Types";

const LoadingSpinner = ({ text }: { text: string }) => (
  <div className="flex items-center gap-2 text-gray-500 py-6">
    <div className="w-5 h-5 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
    <span>{text}</span>
  </div>
);

type TabsProps = {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  incidentData: IncidentResponse | null;
  coverageData: CoverageResponse | null;
  socDeviceData: SocDeviceResponse | null;
  socCellsData: SocCellsResponse[];
  socSummaryData: SocSummaryResponse[];
  socDetailData: SocDetailResponse[];
  imsData: IMSResponse | null;
  socDatosData: SocCellsResponse | null;
  maximoData: MaximoResponse[] | null;
  loadingCoverage: boolean;
  loadingSocDatos: boolean;
  loadingSocDeviceDataDatos: boolean;
  loadingSocSummaryDatos: boolean;
  loadingSocDetailsDatos: boolean;
  loadingSocVoz: boolean;
  loadingSocDeviceDataVoz: boolean;
  loadingSocSummaryVoz: boolean;
  loadingSocDetailsVoz: boolean;
  loadingMaximo: boolean;
  loadingIMS: boolean;
};

const Tabs = ({
  activeTab,
  setActiveTab,
  incidentData,
  coverageData,
  socDeviceData,
  socCellsData,
  socSummaryData,
  socDetailData,
  imsData,
  maximoData,
  loadingCoverage,
  loadingSocVoz,
  loadingSocDeviceDataVoz,
  loadingSocSummaryVoz,
  loadingSocDetailsVoz,
  loadingSocDatos,
  loadingSocDeviceDataDatos,
  loadingSocSummaryDatos,
  loadingSocDetailsDatos,
  loadingMaximo,
  loadingIMS
}: TabsProps) => {
  const { role } = useRole();
  const tabs = [
    { key: "cobertura", label: "Cobertura" },
    { key: "socvoz", label: "SOC Voz - Aprovisionamiento" },
    { key: "socdatos", label: "SOC Datos" },
    ...(["AuraAdmin", "AuraQA", "AuraTec"].includes(role)
      ? [{ key: "maximo", label: "ACBT - Máximo" }]
      : []),
    { key: "resumen", label: "Resumen" },
  ];

  return (
    <div className="mt-4">
      <div className="flex gap-6 text-sm font-medium border-b mb-4">
        {tabs.map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setActiveTab(key)}
            className={`pb-2 ${activeTab === key
              ? "border-b-2 border-blue-500 text-blue-600 font-semibold"
              : "text-gray-700"
              }`}
          >
            {label}
          </button>
        ))}
      </div>

      <div>
        {activeTab === "cobertura" &&
          (loadingCoverage ? (
            <LoadingSpinner text="Cargando Cobertura..." />
          ) : (
            <CoberturaTab coverageData={coverageData} />
          ))}

        {activeTab === "socvoz" &&
          (loadingSocVoz || loadingSocDeviceDataVoz || loadingSocSummaryVoz || loadingSocDetailsVoz || loadingIMS ? (
            <LoadingSpinner text="Cargando SOC Voz..." />
          ) : (
            <SocVozTab
              socDeviceData={socDeviceData}
              socCellsData={socCellsData}
              summaryData={socSummaryData}
              detailData={socDetailData}
              imsData={imsData}
            />
          ))}

        {activeTab === "socdatos" &&
          (loadingSocDatos || loadingSocDeviceDataDatos || loadingSocSummaryDatos || loadingSocDetailsDatos ? (
            <LoadingSpinner text="Cargando SOC Datos..." />
          ) : (
            <SocDatosTab
              socDeviceData={socDeviceData}
              socCellsData={socCellsData}
              summaryData={socSummaryData}
              detailData={socDetailData}
            />
          ))}

        {activeTab === "maximo" &&
          (loadingMaximo ? (
            <LoadingSpinner text="Cargando Máximo..." />
          ) : (
            <MaximoTab maximoData={maximoData} />
          ))}

        {activeTab === "resumen" &&
          (loadingCoverage || loadingSocVoz || loadingSocDeviceDataVoz || loadingSocSummaryVoz || loadingSocDetailsVoz || loadingIMS || loadingSocDatos || loadingSocDeviceDataDatos || loadingSocSummaryDatos || loadingSocDetailsDatos || loadingMaximo ? (
            <LoadingSpinner text="Cargando Resumen..." />
          ) : (
            <ResumenTab
              incidentData={incidentData}
              coverageData={coverageData}
              socDeviceData={socDeviceData}
              socCellsData={socCellsData}
              summaryData={socSummaryData}
              detailData={socDetailData}
              imsData={imsData}
              maximoData={maximoData}
            />
          ))}
      </div>
    </div>
  );
};

export default Tabs;
