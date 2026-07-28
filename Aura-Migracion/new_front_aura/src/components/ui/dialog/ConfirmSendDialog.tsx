import { useState } from "react";
import { toast } from "react-toastify";
import Select, { SelectChangeEvent } from "@mui/material/Select";
import { FormControl, InputLabel, MenuItem, TextField } from "@mui/material";

/* Components */
import IconButton from "../buttons/IconButton";
import Spinner from "../spinner/Spinner";

/* Types */
import { ROLES } from "../../../types/loginTypes";

/* Utils */
import { postDataWithParams } from "../../../utils/getDataAxios";

/* Services */
import { getEstimatesByRole } from "../../../pages/home/resources/services/savedEstimate";

//TODO: Eliminar componente
export const ConfirmSendEstimate = ({
    setOpenSendConfirm,
    file,
    id,
    role,
    setEstimateByProject,
    setIsLoadingEstimate,
  }) => {
    const CLOUD_ESTIMATE_STATUS = [
      {
        id: 1,
        label: "Aprobar",
        value: "aprobado",
      },
      {
        id: 2,
        label:
          role.role === ROLES.AuraUser ? "Devolver a Arquitectura" : "Rechazar",
        value: "rechazado",
      },
    ];
  
    const [loading, setLoading] = useState(false);
    const [estimateStatus, setEstimateStatus] = useState("");
    const [remark, setRemark] = useState("");
  
    const uploadFile = () => {
      if (file) {
        setLoading(true);
        const formData = new FormData();
        formData.append("file", file);
        formData.append("id", id);
        postDataWithParams("/api/utilities/uploadAnyFile", formData, {})
          .then(() => {
            setOpenSendConfirm(false);
            sendEstimate();
          })
          .catch((err) => console.log(err));
      }
    };
  
    const sendEstimate = () => {
      const body = {
        idEstimate: id,
        statusApproved: estimateStatus === "aprobado" ? true : false,
        remark: estimateStatus === "aprobado" ? null : remark,
      };
      postDataWithParams("/api/sendgrid/sendEmailFromPo", body, {})
        .then(() => {
          setOpenSendConfirm(false);
          toast.success("El presupuesto fue enviado con éxito");
          getEstimatesByRole(role, setEstimateByProject, setIsLoadingEstimate);
        })
        .catch((err) => {
          console.error(err);
          toast.error("Hubo un error al enviar el estimado");
        })
        .finally(() => setLoading(false));
    };
  
    const handleChange = (event: SelectChangeEvent) => {
      setEstimateStatus(event.target.value as string);
    };
  
    const sendCloudChoice = () => {      
      setLoading(true);
      postDataWithParams("/api/cli/createResourceIaaC", {}, {
        approve: 'yes',
        idEstimate: id
      })
        .then(() => {
          toast.success(
            "Se realizo el despliegue al repositorio"
          );
          sendCloudEmail()
        })
        .catch((err) => {
          console.error(err);
          toast.error("No fue posible realizar el despliegue");
        })
    };

    const sendCloudEmail = () => {
      const body = {
        idEstimate: id,
        statusApproved: estimateStatus === "aprobado" ? true : false,
        remark: estimateStatus === "aprobado" ? null : remark,
      };
      postDataWithParams("/api/sendgrid/sendEmailFromCloud", body, {})
        .then(() => {
          setOpenSendConfirm(false);
          toast.success(
            "La respuesta a la solicitud se ha enviado correctamente al correo"
          );
          getEstimatesByRole(role, setEstimateByProject, setIsLoadingEstimate);
        })
        .catch((err) => {
          console.error(err);
          toast.error("No fue posible enviar la respuesta");
        })
        .finally(() => setLoading(false));
    }
  
    const handleRemarkChange = (e) => {
      setRemark(e.target.value);
    };
  
    return (
      <>
        {role.role === ROLES.AuraTec && (
          <div>
            <p>
              ¿Estas seguro de enviar el estimado al responsable de Cloud con el
              siguiente archivo adjunto?
            </p>
            <ul className="list-disc ml-8 my-2">
              <li className="font-light">{file?.name}</li>
            </ul>
          </div>
        )}
        <div className="my-6">
          <FormControl fullWidth size="small">
            <InputLabel id="cloudStatus">Seleccionar estado</InputLabel>
            <Select
              labelId="cloudStatus"
              id="cloudStatusSelect"
              value={estimateStatus}
              label="Seleccionar estado"
              onChange={handleChange}
            >
              {CLOUD_ESTIMATE_STATUS.map((item) => (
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
                onChange={handleRemarkChange}
              />
            </div>
          )}
        </div>
  
        <div className="flex justify-end gap-4">
          <IconButton
            text="Cancelar"
            classes="px-3"
            onClick={() => setOpenSendConfirm(false)}
          />
          <IconButton
            text={loading ? <Spinner type="button" /> : "Enviar"}
            classes="px-3"
            onClick={role.role === ROLES.AuraQA ? uploadFile : sendCloudChoice}
          />
        </div>
      </>
    );
  };
  