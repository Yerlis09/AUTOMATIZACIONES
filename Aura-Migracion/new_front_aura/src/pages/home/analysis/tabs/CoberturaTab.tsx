import { CoverageResponse } from "./Types";

type CoberturaTabProps = {
  coverageData: CoverageResponse | null;
};

const CoberturaTab = ({ coverageData }: CoberturaTabProps) => {
  const lteCoverage = coverageData?.LTE?.coverage_message || "Sin datos disponibles";
  const umtsCoverage = coverageData?.UMTS?.coverage_message || "Sin datos disponibles";

  return (
    <div className="bg-white rounded-md shadow-md p-6 text-base space-y-4">
      <h3 className="text-lg font-semibold mb-4">Cobertura</h3>

      <div>
        <p><b>Cobertura LTE:</b> <span className="text-pink-600">{lteCoverage}</span></p>
        <p><b>Cobertura UMTS:</b> <span className="text-pink-600">{umtsCoverage}</span></p>
      </div>
    </div>
  );
};

export default CoberturaTab;
