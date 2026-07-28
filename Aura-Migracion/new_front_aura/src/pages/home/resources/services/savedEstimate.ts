import axios from "axios";
import { toast } from "react-toastify";

/* Utils */
import { postDataWithParams } from "../../../../utils/getDataAxios";

/* Types */
import { ROLES } from "../../../../types/loginTypes";

export const getEstimatesByRole = (
  role,
  setEstimateByProject,
  setIsLoadingEstimate
) => {
  switch (role.role) {
    case ROLES.AuraUser:
      getEstimatesByEmail(
        role.email,
        setEstimateByProject,
        setIsLoadingEstimate
      );
      break;
    case ROLES.AuraUser:
      getEstimatesByStatus(setEstimateByProject, setIsLoadingEstimate);
      break;
  }
};

const getEstimatesByEmail = (
  email: string,
  setEstimateByProject,
  setIsLoadingEstimate
) => {
  setIsLoadingEstimate(true);
  postDataWithParams(
    "/api/listTeams/estimatesByEmail",
    {},
    {
      email,
    }
  )
    .then((res: any) => {
      setEstimateByProject(res);
    })
    .catch(() => {
      toast.error("Error al obtener los estimados.");
    })
    .finally(() => setIsLoadingEstimate(false));
};

const getEstimatesByStatus = (setEstimateByProject, setIsLoadingEstimate) => {
  setIsLoadingEstimate(true);
  postDataWithParams("/api/listTeams/estimatesByStatusCloud", {}, {})
    .then((res: any) => {
      setEstimateByProject(res);
    })
    .catch(() => {
      toast.error("Error al obtener los estimados.");
    })
    .finally(() => setIsLoadingEstimate(false));
};

export const sendEmail = (toEmail, name, content) => {
  const body = {
    toEmail,
    name,
    content,
  };
  axios
    .post("/api/sendgrid/sendMailCreateEstimate", body)
    .then((response) => {
      if (response.status === 200) {
        toast.success("Estimado enviado con exito");
      }
    })
    .catch(() => {
      toast.error("Error al enviar el estimado al correo");
    });
};

export const sendEmailUpdate = (idEstimate, email) => {
  const body = {
    idEstimate,
    email,
  };
  axios
    .post("/api/sendgrid/sendMailUpdateEstimate", body)
    .then((response) => {
      if (response.status === 200) {
        toast.success("Estimado actualizado enviado con exito.");
      }
    })
    .catch((error) => {
      console.error("Error fetching data:", error);
    });
};
