import { Fragment, useEffect, useState } from "react";
import { toast } from "react-toastify";
import { Button, FormControl, TextField, Alert } from "@mui/material";
import CreateIcon from "@mui/icons-material/Create";

/* Components */
import CustomDialog from "./CustomDialog";
import { postDataWithParams } from "../../../utils/getDataAxios";
import axios from "axios";
import Spinner from "../spinner/Spinner";

export const DeployVariables = ({
  open,
  setShowVariablesModal,
  selectedResourceData,
  setSelectedResourceData,
  estimateId,
  resourcesModifiedData,
  setResourcesModifiedData,
  statusToGetVariables,
}) => {
  const [libraryId, setLibraryId] = useState(null);
  const [variablesData, setVariablesData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [updateLoading, setUpdateLoading] = useState(false);
  const [error, setError] = useState({
    status: false,
    message: null,
  });

  useEffect(() => {
    getLibraryId();
    return () => {
      setSelectedResourceData(null);
      setVariablesData(null);
      setError({ status: false, message: null });
    };
  }, []);

  const getLibraryId = () => {
    if (!selectedResourceData)
      return toast.error("No hay recurso seleccionado.");
    setLoading(true);
    postDataWithParams(
      "/api/cli/get-id-library",
      {},
      {
        resource: selectedResourceData?.resourcesTypeName,
        environment: selectedResourceData?.environment,
      }
    )
      .then((idLibrary: number) => {
        setLibraryId(idLibrary);
        statusToGetVariables === 'get' ? getLibraryVariables(idLibrary) : getLibraryUpdatedVariables(idLibrary)
      })
      .catch(() => {
        setError({
          status: true,
          message: "Error al obtener el ID de la librería",
        });
        setLoading(false);
      });
  };

  const getLibraryVariables = (idLibrary: number) => {
    const { id, resourcesTypeName, environment } = selectedResourceData;
    postDataWithParams(
      "/api/cli/get-update-library",
      {
        idEstimate: estimateId,
        groupId: idLibrary,
        resource: resourcesTypeName,
        tempId: id,
        environment: environment,
      },
      {}
    )
      .then((data: any) => {
        setVariablesData(data?.variables);
        handleChecked();
      })
      .catch(() =>
        setError({
          status: true,
          message: "Error al obtener los datos de la librería",
        })
      )
      .finally(() => setLoading(false));
  };

  const getLibraryUpdatedVariables = (idLibrary: number) => {
    postDataWithParams(
      "/api/cli/get-library-from-DyT",
      {},
      { groupId: idLibrary }
    )
      .then((data: any) => {
        setVariablesData(data?.variables);
      })
      .catch(() =>
        setError({
          status: true,
          message: "Error al obtener los datos de la librería",
        })
      )
      .finally(() => setLoading(false));
  };

  const handleChecked = () => {
    const modifyResource = resourcesModifiedData?.map((resourceParent) => {
      if (resourceParent.id === selectedResourceData.id) {
        return { ...resourceParent, selected: true };
      }
      return resourceParent;
    });
    setResourcesModifiedData(modifyResource);
  };

  const handleVariableChange = (event, name) => {
    const { target } = event;
    const valuesUpdated = variablesData?.map((value) => {
      if (value?.name === name) {
        return { ...value, value: target.value };
      }
      return value;
    });
    setVariablesData(valuesUpdated);
  };

  const handleUpdateVariables = () => {
    if (!libraryId) return toast.error("No se encontró el ID de la librería");
    setUpdateLoading(true);
    const url = `/api/cli/update-library?id=${libraryId}`;
    axios
      .put(url, variablesData)
      .then(() => {
        toast.success(
          "Las variables de la librería fueron actualizadas con éxito"
        );
      })
      .catch(() =>
        toast.error("Error al actualizar las variables de la librería")
      )
      .finally(() => {
        setUpdateLoading(false);
        setShowVariablesModal(false);
      });
  };

  const disableButton = () => {
    if (setVariablesData.length < 0) return;
    return variablesData.some((variable) => variable.value === "");
  };

  return (
    <CustomDialog
      open={open}
      title="Variables de despliegue"
      maxWidth="sm"
      handleClose={() => setShowVariablesModal(false)}
    >
      {loading ? (
        <div className="flex flex-col px-8 gap-4 py-8">
          <Spinner />
          <p className="text-center">
            Se está cargando la información de las variables pertenecientes a la
            librería del recurso...
          </p>
        </div>
      ) : error?.status ? (
        <Alert severity="error">{error?.message}</Alert>
      ) : (
        <>
          <div className="grid grid-cols-2 gap-3">
            {variablesData?.map((variable) => (
              <Fragment key={variable?.name}>
                <FormControl fullWidth>
                  <TextField
                    label="Nombre de variable"
                    id="filled-size-small"
                    defaultValue={variable?.name}
                    disabled={true}
                    size="small"
                  />
                </FormControl>
                <FormControl fullWidth>
                  <TextField
                    onChange={(e) => handleVariableChange(e, variable?.name)}
                    value={variable?.value}
                    label="Valor de variable"
                    id="filled-size-small"
                    size="small"
                  />
                </FormControl>
              </Fragment>
            ))}
          </div>
          <div className="flex justify-end mt-4">
            {updateLoading ? (
              <Spinner />
            ) : (
              <Button
                variant="text"
                size="small"
                onClick={handleUpdateVariables}
                startIcon={<CreateIcon fontSize="small" />}
                disabled={disableButton()}
              >
                Actualizar variables
              </Button>
            )}
          </div>
        </>
      )}
    </CustomDialog>
  );
};
