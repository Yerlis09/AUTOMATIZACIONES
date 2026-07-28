import { useEffect, useState } from "react";
import { toast } from "react-toastify";
import {
  Button,
  Card,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  SelectChangeEvent,
} from "@mui/material";

/* Components */
import CustomDialog from "./CustomDialog";
import Spinner from "../spinner/Spinner";

/* Custom Hooks */
import { Role } from "../../../hooks/useGetRoles";
import { postDataWithParams } from "../../../utils/getDataAxios";

type Props = {
  open: boolean;
  setOpenModal: (value: boolean) => void;
  role: Role | null;
  getRoles: () => void;
};

export type APIDaResponse = {
  groupAd: string;
};

export const UpdateRoleDialog = (props: Props) => {
  const { open, setOpenModal, role, getRoles } = props;
  const [loading, setLoading] = useState(false);
  const [daRolesGroups, setDaRolesGroups] = useState<APIDaResponse[]>([]);
  const [selectedGroupDa, setSelectedGroupDa] = useState(role?.groupDa || "");

  useEffect(() => {
    getRolesDaGroups();
  }, []);

  const getRolesDaGroups = () => {
    setLoading(true);
    postDataWithParams("/api/roles/listAllRoles", {}, {})
      .then((data: APIDaResponse[]) => {
        setDaRolesGroups(data);
      })
      .catch(() => {
        toast.error("Error al obtener la información del directorio activo");
      })
      .finally(() => setLoading(false));
  };

  const updateRole = () => {
    setLoading(true);
    postDataWithParams(
      "/api/roles/updateAllRoles",
      {
        idRole: role?.idRole,
        role: role?.role,
        groupDa: selectedGroupDa,
      },
      {}
    )
      .then(() => {
        setOpenModal(false);
        getRoles();
      })
      .catch(() => {
        toast.error("Error al actualizar el rol seleccionado");
      })
      .finally(() => setLoading(false));
  };

  const handleChangeGroup = (event: SelectChangeEvent) => {
    setSelectedGroupDa(event.target.value as string);
  };

  const disableButton = () => {
    if (selectedGroupDa !== role?.groupDa) return false;
    return true;
  };

  return (
    <CustomDialog
      open={open}
      title={"Actualización de rol"}
      maxWidth="sm"
      handleClose={() => setOpenModal(false)}
    >
      {loading ? (
        <Spinner />
      ) : (
        <div>
          <Card className="mb-6 p-2">
            <p>
              <span className="font-bold mr-2">Rol:</span>
              {role?.role}
            </p>
          </Card>
          <FormControl size="small" fullWidth>
            <InputLabel id="demo-simple-select-label">
              Ingrese el nuevo grupo para el rol
            </InputLabel>
            <Select
              value={selectedGroupDa}
              label="Ingrese el nuevo grupo para el role"
              onChange={handleChangeGroup}
            >
              {daRolesGroups?.map((daGroup) => (
                <MenuItem key={daGroup?.groupAd} value={daGroup?.groupAd}>
                  {daGroup?.groupAd}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <div className="flex justify-end mt-4">
            <Button
              onClick={updateRole}
              disabled={disableButton()}
              variant="outlined"
            >
              Actualizar
            </Button>
          </div>
        </div>
      )}
    </CustomDialog>
  );
};
