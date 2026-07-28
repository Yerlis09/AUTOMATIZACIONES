import { useEffect, useRef, useState } from "react";
import {
  Alert,
  Button,
  Card,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  SelectChangeEvent,
  TextField,
} from "@mui/material";
import { toast } from "react-toastify";

import CustomDialog from "./CustomDialog";
import { postDataWithParams } from "../../../utils/getDataAxios";
import useRole from "../../../hooks/useRole";
import axios from 'axios';

export const DeleteCellTrainDialog = ({
  type,
  setOpenDeleteModal,
  openDeleteModal,
  getData,
}) => {
  const toastRef = useRef(null);

  const handleDelete = (id) => {
    toastRef.current = toast(
      "Se esta eliminando el tren, por favor espere...",
      { isLoading: true }
    );
    postDataWithParams(
      `/api/listTeams/${type === "train" ? "deleteTrain" : "deleteCell"}`,
      {},
      type === "train" ? { idTrain: id } : { idCell: id }
    )
      .then(() => {
        toast.update(toastRef.current, {
          render: `${type === "train" ? "El tren" : "La célula"} ha sido ${
            type === "train" ? "eliminado" : "eliminada"
          }  con éxito`,
          type: toast.TYPE.SUCCESS,
          isLoading: false,
          autoClose: 3000,
        });
        getData();
      })
      .catch(() =>
        toast.update(toastRef.current, {
          render: `Error al eliminar ${
            type === "train" ? "el tren" : "la célula"
          }`,
          type: "error",
          isLoading: false,
          autoClose: 5000,
        })
      )
      .finally(() =>
        setOpenDeleteModal({
          open: false,
          trainData: null,
        })
      );
  };

  return (
    <CustomDialog
      open={openDeleteModal.open}
      title={`Eliminación de ${type === "train" ? "Tren" : "Célula"}`}
      maxWidth="sm"
      handleClose={() => setOpenDeleteModal({ open: false, data: null })}
    >
      ¿Esta seguro que desea eliminar{" "}
      {type === "train" ? "el siguiente tren?" : "la siguiente célula?"}
      <Card className="my-4 p-3">
        <p className="font-bold">
          {type === "train"
            ? openDeleteModal?.data?.teamName
            : openDeleteModal?.data?.cellName}
        </p>
      </Card>
      <Alert severity="warning">Esta operación es irreversible.</Alert>
      <div className="flex gap-4 mt-4 justify-end">
        <Button
          variant="outlined"
          onClick={() =>
            handleDelete(
              type === "train"
                ? openDeleteModal?.data?.idTeam
                : openDeleteModal?.data?.idCell
            )
          }
        >
          Eliminar
        </Button>
        <Button
          variant="outlined"
          onClick={() => setOpenDeleteModal({ open: false, data: null })}
        >
          Cancelar
        </Button>
      </div>
    </CustomDialog>
  );
};

export const CreateUpdateCellDialog = ({
  openCreateDialog,
  setOpenCreateDialog,
  getData,
}) => {
  const [cellName, setCellName] = useState("");
  const [train, setTrain] = useState("");
  const [trainData, setTrainData] = useState([]);
  const [status, setStatus] = useState({
    loading: false,
    error: false,
  });
  const { user } = useRole();
  const toastRef = useRef(null);
  
  useEffect(() => {
    getTrainsData();
  }, []);

  useEffect(() => {
    if (openCreateDialog.type === 'update') {
      setCellName(openCreateDialog?.cell?.cellName)
      setTrain(openCreateDialog?.cell?.idTeam?.idTeam)
    }
  }, [openCreateDialog])
  
  const getTrainsData = () => {
    setStatus((prev) => ({ ...prev, loading: true }));
    postDataWithParams("/api/listTeams/getTeams", {}, {})
      .then((data: any) => setTrainData(data?.serviceResponse))
      .catch(() => {
        setStatus((prev) => ({ ...prev, error: true }));
        toast.error("Error al obtener los trenes");
      })
      .finally(() => setStatus((prev) => ({ ...prev, loading: false })));
  };

  const handleChange = (event: SelectChangeEvent) => {
    setTrain(event.target.value as string);
  };  

  const handleCreateCell = () => {
    toastRef.current = toast(`Se esta creando ${openCreateDialog?.type === 'create' ? 'creando' : 'actualizando'} la célula, por favor espere...`, {
      isLoading: true,
    });
    const bodyCreate = {
      idTrain: train,
      cellName: cellName,
      userCreateCell: user,
    }
    const bodyUpdate = {...bodyCreate, userModifyCell: user}
    if (openCreateDialog?.type === 'create') {
      postDataWithParams(
        `/api/listTeams/createCell`,
        bodyCreate,
        {}
      )
        .then(() => {
          toast.update(toastRef.current, {
            render: `La célula ha sido creada con éxito`,
            type: toast.TYPE.SUCCESS,
            isLoading: false,
            autoClose: 3000,
          });
          getData();
        })
        .catch((err) =>
          toast.update(toastRef.current, {
            render: `Error: ${err?.response?.data?.serviceResponse}`,
            type: "error",
            isLoading: false,
            autoClose: 5000,
          })
        )
        .finally(() => handleClose());
    } else {
      axios.put(
        `/api/listTeams/updateCell`,
        bodyUpdate,
        {}
      )
        .then(() => {
          toast.update(toastRef.current, {
            render: `La célula ha sido actualizada con éxito`,
            type: toast.TYPE.SUCCESS,
            isLoading: false,
            autoClose: 3000,
          });
          getData();
        })
        .catch((err) =>
          toast.update(toastRef.current, {
            render: `Error: ${err?.response?.data?.serviceResponse}`,
            type: "error",
            isLoading: false,
            autoClose: 5000,
          })
        )
        .finally(() => handleClose());
    }
  };

  const handleClose = () => {
    setCellName("");
    setTrain("");
    setOpenCreateDialog({
      open: false,
      type: null,
      cell: null
    });
  };

  return (
    <CustomDialog
      open={openCreateDialog.open}
      title="Creación de Célula"
      maxWidth="sm"
      handleClose={handleClose}
    >
      <FormControl fullWidth>
        <InputLabel id="demo-simple-select-label">
          Selecciona el tren
        </InputLabel>
        <Select
          labelId="demo-simple-select-label"
          id="demo-simple-select"
          value={train}
          label="Selecciona el tren"
          size="small"
          disabled={status.loading || status.error}
          onChange={handleChange}
        >
          {trainData.map((train) => (
            <MenuItem value={train.idTeam} key={train.idTeam}>
              {train.teamName}
            </MenuItem>
          ))}
        </Select>
      </FormControl>
      <TextField
        value={cellName}
        label="Ingresa el nombre del tren a crear"
        size="small"
        className="w-full my-4"
        onChange={(e) => setCellName(e.target.value)}
      />
      <Alert severity="info">
        El nombre debe ser diferente a los que ya existen actualmente
      </Alert>
      <div className="flex gap-4 mt-4 justify-end">
        <Button variant="outlined" onClick={handleClose}>
          Cancelar
        </Button>
        <Button
          variant="outlined"
          disabled={!cellName || !train}
          onClick={handleCreateCell}
        >
          {openCreateDialog?.type === 'create' ? 'Crear' : 'Actualizar'}
        </Button>
      </div>
    </CustomDialog>
  );
};
