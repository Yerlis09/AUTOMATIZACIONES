import TooltipIconButton from "./TooltipIconButton";
import { toast } from "react-toastify";

/* Types */
import { STATUS } from "../../../types/estimatesTypes";
import { ROLES } from "../../../types/loginTypes";

/* Hooks */
import useRole from "../../../hooks/useRole";
import { useState } from "react";
import CustomDialog from "../dialog/CustomDialog";
import IconButton from "./IconButton";
import { postDataWithParams } from "../../../utils/getDataAxios";
import {
  InputLabel,
  TextField,
} from "@mui/material";
import Spinner from "../spinner/Spinner";

type Props = {
  estimate: any;
  getEstimatesByStatus: () => void;
};

export const RejectCloudButton = (props: Props) => {
  const { estimate, getEstimatesByStatus } = props;
  const [openSendModal, setOpenSendModal] = useState(false);
  const [remark, setRemark] = useState("");
  const [loading, setLoading] = useState(false);

  const { role } = useRole();

  const sendCloudEmail = () => {
    const body = {
      idEstimate: estimate?.id,
      statusApproved: false,
      remark: remark,
    };
    setLoading(true)
    postDataWithParams("/api/sendgrid/sendEmailFromCloud", body, {})
      .then(() => {
        setOpenSendModal(false);
        toast.success(
          "La respuesta a la solicitud se ha enviado correctamente al correo"
        );
        getEstimatesByStatus();
      })
      .catch((err) => {
        console.error(err);
        toast.error(
          "No fue posible enviar la respuesta a la solicitud al correo"
        );
      })
      .finally(() => setLoading(false));
  };

  if (
    role !== ROLES.AuraUser ||
    estimate.idStatusEstimatesCloud === STATUS.rejected ||
    estimate.idStatusEstimatesCloud === STATUS.completed ||
    estimate.idStatusEstimatesCloud === STATUS.returned ||
    estimate.idStatusEstimatesCloud === ""
  ) {
    return null;
  }

  return (
    <>
      <TooltipIconButton
        icon="close"
        tooltipText="Rechazar despliegue"
        action={() => setOpenSendModal(true)}
      />
      <CustomDialog
        open={openSendModal}
        title="Rechazar despliegue"
        maxWidth="sm"
        handleClose={() => setOpenSendModal(false)}
      >
        <>
          <p>
            Al rechazar el despliegue el estado de la cotización cambiará a <b>Rechazado </b>
            y será devuelta al arquitecto correspondiente.
          </p>
          <div className="my-6">
            <div className="mt-6">
              <InputLabel id="cloudStatusText">
                Ingrese el motivo de rechazo
              </InputLabel>
              <TextField
                fullWidth
                id="cloudStatusText"
                multiline
                maxRows={4}
                className="mt-2"
                onChange={(e) => setRemark(e.target.value)}
              />
            </div>
          </div>
          <div className="flex justify-end gap-4">
            <IconButton
              text="Cancelar"
              classes="px-3"
              onClick={() => setOpenSendModal(false)}
            />
            <IconButton
              text={loading ? <Spinner type="button" /> : "Enviar"}
              classes="px-3"
              onClick={sendCloudEmail}
            />
          </div>
        </>
      </CustomDialog>
    </>
  );
};
