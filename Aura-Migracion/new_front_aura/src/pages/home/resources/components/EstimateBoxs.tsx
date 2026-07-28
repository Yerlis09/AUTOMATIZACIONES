import { useEffect } from "react";
import AddIcon from "@mui/icons-material/Add";
import classNames from "classnames";
import CloseIcon from "@mui/icons-material/Close";

/* Custom Hooks */
import { useResourcesStore } from "../../../../stores";

const EstimateBoxs = () => {
  const estimates = useResourcesStore((state) => state.estimates);
  const activeEstimate = useResourcesStore((state) => state.activeEstimate);
  const addEstimate = useResourcesStore((state) => state.addEstimate);
  const setInitialActiveEstimate = useResourcesStore(
    (state) => state.setInitialActiveEstimate
  );
  const updateActiveEstimate = useResourcesStore(
    (state) => state.updateActiveEstimate
  );
  const updatingStatus = useResourcesStore((state) => state.updatingStatus);
  const deleteEstimate = useResourcesStore((state) => state.deleteEstimate);

  useEffect(() => {
    setInitialActiveEstimate();
  }, []);
  
  return (
    <div className="flex">
      {estimates.map((estimate) => (
        <div
          key={estimate?.id}
          className={classNames(
            "border cursor-pointer flex min-w-[180px] justify-between items-center py-3 pr-2",
            activeEstimate === estimate.id ? "bg-white" : "bg-gray-200"
          )}
        >
          <button
            className="text-left flex-1 h-full pl-3"
            onClick={() => updateActiveEstimate(estimate?.id)}
          >
            {estimate.name ? estimate.name : "Tu Estimado"}
          </button>
          {!updatingStatus && (
            <CloseIcon
              onClick={() => deleteEstimate(estimate.id)}
              className="text-gray-400 w-5 h-5 hover:text-brand-300"
            />
          )}
        </div>
      ))}
      {!updatingStatus ? (
        <div
          className="bg-brand-300 py-3 border-b px-4 cursor-pointer"
          onClick={addEstimate}
        >
          <AddIcon className="text-white text-lg" />
        </div>
      ) : null}
    </div>
  );
};

export default EstimateBoxs;
