import { useState } from "react";

import { Estimate, STATUS } from "../../../types/estimatesTypes";
import CustomDialog from "./CustomDialog";
import TooltipIconButton from "../buttons/TooltipIconButton";
import { Card } from "@mui/material";

export const SeeAnotations = ({ estimate }) => {
  const [showAnnotations, setShowAnnotations] = useState(false);

  const showSeeAnnotations = (estimate: Estimate) => {
    if (
      estimate.idStatusEstimatesPo === STATUS.rejected ||
      estimate.idStatusEstimatesCloud === STATUS.rejected ||
      estimate.idStatusEstimate === STATUS.rejected ||
      estimate.idStatusEstimate === STATUS.returned
    ) {
      return true;
    }
    return false;
  };

  return (
    <>
      {showSeeAnnotations(estimate) && (
        <TooltipIconButton
          icon="annotations"
          tooltipText="Ver Anotaciones"
          action={() => setShowAnnotations(true)}
        />
      )}
      <CustomDialog
        open={showAnnotations}
        maxWidth="sm"
        title="Motivo de devolución o rechazo de estimado"
        handleClose={() => setShowAnnotations(false)}
      >
        <Card className='py-2 px-3'>
          <p>
            <span className="font-bold mr-2">Motivo: </span>
            {estimate?.remarks}
          </p>
        </Card>
      </CustomDialog>
    </>
  );
};
