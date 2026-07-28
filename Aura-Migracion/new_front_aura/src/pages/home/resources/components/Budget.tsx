import { useState, useEffect } from "react";
import DeleteOutlineOutlinedIcon from "@mui/icons-material/DeleteOutlineOutlined";

/* Components */
import EstimateBoxs from "./EstimateBoxs";
import EmptyEstimate from "./EmptyEstimate";
import SelectedEstimate from "./SelectedEstimate";
import Card from "../../../../components/ui/card/Card";
import IconButton from "../../../../components/ui/buttons/IconButton";
import CustomDialog from "../../../../components/ui/dialog/CustomDialog";
import SaveEstimate from "./SaveEstimate";
import TableCosts from "./TableCosts";
import GetTransversalCosts from "./GetTransversalCosts";
import { InputForEstimateName } from "../../../../components/resources/InputForEstimateName";

/* Types */
import { Estimate, Resource } from "../../../../types/estimatesTypes";

/* Hooks */
import { useResourcesStore } from "../../../../stores";
import { useUpdateEstimate } from '../../../../hooks/useUpdateEstimate';

const Budget = () => {
  const [openRemoveDialog, setOpenRemoveDialog] = useState(false);
  const [activeEstimateData, setActiveEstimateData] = useState<Estimate | null>(
    null
  );

  const estimates = useResourcesStore((state) => state.estimates);
  const activeEstimate = useResourcesStore((state) => state.activeEstimate);
  const deleteEstimate = useResourcesStore((state) => state.deleteEstimate);

  useUpdateEstimate();

  useEffect(() => {
    getEstimateDataToShow();
  }, [activeEstimate, estimates]);

  const getEstimateDataToShow = (): void => {
    const findActiveEstimateById = estimates.find(
      (estimate: Estimate) => estimate.id === activeEstimate
    );
    setActiveEstimateData(findActiveEstimateById);
  };

  const handleRemoveEstimate = () => {
    deleteEstimate(activeEstimate);
    setOpenRemoveDialog(false);
  };

  return (
    <>
      <EstimateBoxs />
      <Card className="border border-gray-100">
        <div className="flex items-center gap-10 px-2">
          <InputForEstimateName />
          <IconButton
            onClick={() => setOpenRemoveDialog(true)}
            icon={<DeleteOutlineOutlinedIcon />}
            variant="onlyIcon"
          />
        </div>
        {activeEstimateData?.products?.length > 0 ? (
          activeEstimateData?.products?.map((resource: Resource) => (
            <SelectedEstimate key={resource.id} resource={resource} />
          ))
        ) : (
          <EmptyEstimate />
        )}
        {activeEstimateData?.products?.length > 0 && (
          <>
            <TableCosts activeEstimateData={activeEstimateData} />
            <div className="flex items-center justify-end gap-6 mt-6">
              <GetTransversalCosts activeEstimateData={activeEstimateData} />
              <SaveEstimate />
            </div>
          </>
        )}
      </Card>
      <CustomDialog
        open={openRemoveDialog}
        title="Eliminar Estimado"
        handleClose={() => setOpenRemoveDialog(false)}
      >
        ¿Estas seguro que deseas eliminar este estimado?
        <div className="mt-4 flex gap-3 justify-end">
          <IconButton
            classes="px-3 hover:bg-blue-300 text-blue-300 border-blue-300"
            onClick={handleRemoveEstimate}
            text="Eliminar"
          />
          <IconButton
            classes="px-3 hover:bg-blue-300 text-blue-300 border-blue-300"
            onClick={() => setOpenRemoveDialog(false)}
            text="Cancelar"
          />
        </div>
      </CustomDialog>
    </>
  );
};

export default Budget;
