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
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  TextField,
} from "@mui/material";
import Spinner from "../spinner/Spinner";

type Props = {
  estimate: any;
  getEstimatesByEmail: () => void;
};

const PO_ESTIMATE_STATUS = [
  {
    id: 1,
    label: "Aprobar",
    value: "aprobado",
  },
  {
    id: 2,
    label: "Devolver a Arquitectura",
    value: "rechazado",
  },
];

export const SendPOButton = (props: Props) => {
  const { estimate, getEstimatesByEmail } = props;
  const [openSendModal, setOpenSendModal] = useState(false);
  const [estimateStatus, setEstimateStatus] = useState("");
  const [remark, setRemark] = useState("");
  const [loading, setLoading] = useState(false);

  const { role } = useRole();

  const handleSendEstimatePo = () => {
    if (!estimate) return;
    if (!estimate.file) {
      return toast.error("No se ha asignado ningún archivo al estimado");
    }
    setOpenSendModal(true);
  };

  const uploadFile = () => {
    if (!estimate?.file) return;
    setLoading(true);
    const formData = new FormData();
    formData.append("file", estimate?.file);
    formData.append("id", estimate?.id);
    postDataWithParams("/api/utilities/uploadAnyFile", formData, {})
      .then(() => {
        setOpenSendModal(false);
        sendEstimate();
      })
      .catch(() => {
        setLoading(false);
        toast.error("Error al subir el archivo del estimado");
      });
  };

  const sendEstimate = () => {
    const body = {
      idEstimate: estimate?.id,
      statusApproved: estimateStatus === "aprobado" ? true : false,
      remark: estimateStatus === "aprobado" ? null : remark,
    };
    postDataWithParams("/api/sendgrid/sendEmailFromPo", body, {})
      .then(() => {
        setOpenSendModal(false);
        toast.success("El presupuesto fue enviado con éxito");
        getEstimatesByEmail();
      })
      .catch((err) => {
        console.error(err);
        toast.error("Hubo un error al enviar el estimado");
      })
      .finally(() => setLoading(false));
  };

  if (
    role !== ROLES.AuraUser ||
    estimate.idStatusEstimatesPo === STATUS.rejected ||
    estimate.idStatusEstimatesPo === STATUS.completed ||
    estimate.idStatusEstimatesPo === STATUS.sentCloud ||
    estimate.idStatusEstimatesPo === STATUS.returned
  ) {
    return null;
  }

  return (
    <>
      <TooltipIconButton
        icon="send"
        tooltipText="Enviar presupuesto"
        action={handleSendEstimatePo}
      />
      <CustomDialog
        open={openSendModal}
        title="Confirmacion de envio de presupuesto"
        maxWidth="sm"
        handleClose={() => setOpenSendModal(false)}
      >
        <>
          <div>
            <p>
              ¿Estas seguro de enviar el estimado al responsable de Cloud con el
              siguiente archivo adjunto?
            </p>
            <ul className="list-disc ml-8 my-2">
              <li className="font-bold">{estimate?.file?.name}</li>
            </ul>
          </div>
          <div className="my-6">
            <FormControl fullWidth size="small">
              <InputLabel id="poStatus">Seleccionar estado</InputLabel>
              <Select
                labelId="poStatus"
                id="poStatusSelect"
                value={estimateStatus}
                label="Seleccionar estado"
                onChange={(e) => setEstimateStatus(e.target.value as string)}
              >
                {PO_ESTIMATE_STATUS.map((item) => (
                  <MenuItem key={item.id} value={item.value}>
                    {item.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            {estimateStatus === "rechazado" && (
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
            )}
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
              onClick={uploadFile}
            />
          </div>
        </>
      </CustomDialog>
    </>
  );
};
