import { useEffect, useState } from "react";
import { useResourcesStore } from "../../stores";

export const InputForEstimateName = () => {
  const [estimateName, setEstimateName] = useState("");

  const estimates = useResourcesStore((state) => state.estimates);
  const activeEstimate = useResourcesStore((state) => state.activeEstimate);
  const updatingStatus = useResourcesStore((state) => state.updatingStatus);
  const updateEstimateName = useResourcesStore(
    (state) => state.updateEstimateName
  );  

  useEffect(() => {
    if(updatingStatus) {
      setEstimateName(estimates[0].name);
    } 
  }, [])

  useEffect(() => {
    if(updatingStatus) return;
    findActiveEstimateName();
  }, [activeEstimate]);

  useEffect(() => {
    updateEstimateName(estimateName);
  }, [estimateName]);

  const findActiveEstimateName = () => {
    const estimateData = estimates.find(
      (estimate) => estimate.id === activeEstimate
    );
    if (estimateData) {
      setEstimateName(estimateData.name);
    }
  };

  const handleEstimateName = (event: React.ChangeEvent<HTMLInputElement>) => {
    const { target } = event;
    setEstimateName(target.value);
  };

  return (
    <input
      type="text"
      placeholder="Ingresa el nombre del estimado"
      value={estimateName}
      onInput={handleEstimateName}
      className="my-4 border-b-2 w-full py-2 focus:outline-none hover:border-blue-300"
    />
  );
};
