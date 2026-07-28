import { useState } from "react";
import { toast } from "react-toastify";

/* Utils */
import { postDataWithParams } from "../../../../utils/getDataAxios";

/* Hooks */
import Spinner from "../../../../components/ui/spinner/Spinner";
import { useResourcesStore } from '../../../../stores';

const GetTransversalCosts = ({ activeEstimateData }) => {
  const [loading, setLoading] = useState(false);

  const updateEstimateTotals = useResourcesStore((state) => state.updateEstimateTotals)

  const getTransversalCosts = () => {
    if (!activeEstimateData) return;

    let hasEmptyEnvironment = false;

    activeEstimateData?.products?.forEach((product) => {
      if (!product.environment) {
        hasEmptyEnvironment = true;
      }
    });

    if (hasEmptyEnvironment) {
      return toast.warning("Todos los recursos deben tener ambiente seleccionado");
    }

    setLoading(true);

    const dataToSend = activeEstimateData?.products?.map((product) => {
      return {
        id: product.idResourceType,
        environment: product.environment,
      };
    });

    postDataWithParams("/api/resourceTypeList/costTransversal", dataToSend)
      .then((res: any) => transversalCosts(res))
      .catch(() => toast.error("Error al obtenes los costos transversales"))
      .finally(() => setLoading(false));
  };

  const transversalCosts = (environments) => {
    const development = {
      ...activeEstimateData.costDev,
      transversalCost: environments?.development?.copCost || 0,
    };
    const prod = {
      ...activeEstimateData.costProd,
      transversalCost: environments?.prod?.copCost || 0,
    };
    updateEstimateTotals(activeEstimateData.id, development, prod, activeEstimateData?.supremeTotal)
    toast.success("Costos transversales añadidos al estimado");
  };

  return (
    <button
      onClick={getTransversalCosts}
      className="border rounded px-4 py-2 border-brand-300 text-brand-300 hover:bg-brand-300 hover:text-white hover:font-semibold disabled:bg-gray-200 disabled:border-gray-300 disabled:text-gray-400"
      disabled={loading}
    >
      {loading ? <Spinner type="button"/> : "Obtener Costos Transversales"}
    </button>
  );
};

export default GetTransversalCosts;
