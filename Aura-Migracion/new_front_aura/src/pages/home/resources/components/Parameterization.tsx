import axios from "axios";
import EmailOutlinedIcon from "@mui/icons-material/EmailOutlined";
import AttachMoneyIcon from "@mui/icons-material/AttachMoney";
import PersonOutlineOutlinedIcon from "@mui/icons-material/PersonOutlineOutlined";
import { useEffect, useState } from "react";
import { Alert } from "@mui/material";
import { toast } from "react-toastify";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

/* Components */
import FirstIconInput from "../../../../components/ui/inputs/FirstIconInput";
import IconButton from "../../../../components/ui/buttons/IconButton";
import Spinner from "../../../../components/ui/spinner/Spinner";

/* Utils */
import { postDataWithParams } from "../../../../utils/getDataAxios";

type Params = {
  timestamp: Date;
  message: string;
  serviceResponse: ServiceResponse[];
};

type ServiceResponse = {
  idCell: number;
  idTeam: IDTeam;
  cellName: string;
};

type IDTeam = {
  idTeam: number;
  teamName: string;
};

const Parameterization = () => {
  const queryClient = useQueryClient();
  const [formData, setFormData] = useState({
    id: 1,
    parameterName: "",
    parameterEmail: "",
    parameterTrm: 0,
  });  

  useEffect(() => {
    
  }, []);

  const getParametrizationParams = () => {
    return postDataWithParams("/api/utilities/getInfoParameterization")
      .then((res: Params) => {
        return res;
      })
      .catch((err) => {
        return err;
      });
  };

  const { data, isLoading } = useQuery(
    ["parametrizationParams"],
    getParametrizationParams
  );

  useEffect(() => {
    if (data) {
      setFormData({
        ...formData,
        parameterName: data?.parameterName,
        parameterEmail: data?.parameterEmail,
        parameterTrm: data?.parameterTrm,
      });
    }
  }, [data]);

  const mutation = useMutation(
    () => axios.post("/api/utilities/updateInfoParameterization", formData),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(["parametrizationParams"]);
        toast.success("Se actualizaron los datos de parametrización");
      },
    }
  );

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleParamsUpdate = () => {
    mutation.mutate();
  };

  const disableUpdateButton = !formData.parameterEmail || !formData.parameterName || !formData.parameterTrm;  

  return (
    <div>
        {isLoading ? (
          <Spinner />
        ) : data?.response?.status === 404 ? (
          <Alert severity="error">
            No fue posible obtener los datos de parametrización
          </Alert>
        ) : (
          <div className="px-4">
            <div className="my-2 max-w-lg">
              <p className="mb-2">Ingresa el nombre del asignado en Cloud</p>
              <FirstIconInput
                placeholder="Usuario Cloud"
                name="parameterName"
                variant="single"
                icon={<PersonOutlineOutlinedIcon />}
                value={formData.parameterName}
                onChange={handleChange}
              />
            </div>
            <div className="my-2 max-w-lg">
              <p className="mb-2">Ingrese el email del usuario Cloud</p>
              <FirstIconInput
                placeholder="Email Cloud"
                name="parameterEmail"
                variant="single"
                icon={<EmailOutlinedIcon />}
                value={formData.parameterEmail}
                onChange={handleChange}
              />
            </div>
            <div className="my-2 max-w-lg">
              <p className="mb-2">Ingrese la nueva TRM del día</p>
              <FirstIconInput
                placeholder="TRM"
                name="parameterTrm"
                variant="single"
                icon={<AttachMoneyIcon />}
                value={formData.parameterTrm}
                onChange={handleChange}
              />
            </div>
            <IconButton
              classes="px-3 py-1 mt-5 mb-2 min-w-[120px]"
              onClick={handleParamsUpdate}
              disabled={disableUpdateButton}
              text={
                mutation.isLoading ? <Spinner type="button" /> : "Actualizar"
              }
            />
          </div>
        )}
    </div>
  );
};

export default Parameterization;
