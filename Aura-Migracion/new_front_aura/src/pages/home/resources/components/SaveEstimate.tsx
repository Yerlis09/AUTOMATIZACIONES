import { useRef } from "react";

/* Custom Hooks */
import { useSaveEstimate } from "../../../../hooks/useSaveEstimate";
import { useResourcesStore } from '../../../../stores';

/* Components */
import TooltipCustom from "../../../../components/ui/tooltip/TooltipCustom";
import Spinner from "../../../../components/ui/spinner/Spinner";

const SaveEstimate = () => {
  const { disabledButton, noNamePresentOnEstimates, saveNewEstimate, updateEstimate, loading } =
    useSaveEstimate();

  const updatingStatus = useResourcesStore((state) => state.updatingStatus);
  const buttonRef = useRef(null);

  const handleAddEstimates = () => {
    if (updatingStatus) {
      updateEstimate();
    } else {
      saveNewEstimate();
    }
  };

  return (
    <div className="flex items-center gap-4">
      <button
        onClick={handleAddEstimates}
        ref={buttonRef}
        disabled={disabledButton() || noNamePresentOnEstimates()}
        className="border rounded px-4 py-2 border-brand-300 text-brand-300 hover:bg-brand-300 min-w-[175px] hover:text-white hover:font-semibold disabled:bg-gray-200 disabled:border-gray-300 disabled:text-gray-400"
      >
        {loading ? (
          <Spinner type="button" />
        ) : updatingStatus ? (
          "Actualizar Estimado"
        ) : (
          "Guardar Estimados"
        )}
      </button>
      <TooltipCustom
        title="Debe llenar todos los campos del formulario principal y el nombre del estimado."
        placement="top"
      />
    </div>
  );
};

export default SaveEstimate;
