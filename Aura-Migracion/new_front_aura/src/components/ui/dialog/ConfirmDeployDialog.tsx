import { useEffect, useState } from "react";
import { toast } from "react-toastify";
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
  Button,
  FormControlLabel,
  Switch,
} from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import classNames from "classnames";
import EditIcon from "@mui/icons-material/Edit";

/* Components */
import { DeployVariables } from "./DeployVariables";
import CustomDialog from "./CustomDialog";
import Spinner from "../spinner/Spinner";

/* Utils */
import { postDataWithParams } from "../../../utils/getDataAxios";

type Props = {
  open: boolean;
  estimateId: string;
  resourcesToDeploy: any;
  setOpenDeployModal: (status: boolean) => void;
  getEstimatesByStatus: () => void;
  setOpenSendModal: (status: boolean) => void;
};

export const ConfirmDeployDialog = (props: Props) => {
  const {
    open,
    setOpenDeployModal,
    getEstimatesByStatus,
    estimateId,
    setOpenSendModal,
    resourcesToDeploy,
  } = props;

  const [showVariablesModal, setShowVariablesModal] = useState(false);
  const [selectedResourceData, setSelectedResourceData] = useState(null);
  const [resourcesModifiedData, setResourcesModifiedData] = useState([]);
  const [statusToGetVariables, setStatusToGetVariables] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    getResourcesModified();
  }, [resourcesToDeploy]);

  const getResourcesModified = () => {
    if (resourcesToDeploy?.length <= 0) return;
    const modifiedResources = resourcesToDeploy?.map((resource) => ({
      ...resource,
      selected: false,
    }));
    setResourcesModifiedData(modifiedResources);
  };

  const handleDeployResources = () => {
    const resourceData = resourcesModifiedData.map((resource) => {
      return {
        resource: resource?.resourcesTypeName,
        environment: resource?.environment,
        tempId: resource?.id,
      };
    });
    const dataForDeploy = {
      idEstimate: estimateId,
      resourcesToDeploy: [...resourceData],
    };
    setLoading(true);
    postDataWithParams("/api/cli/data-test", dataForDeploy, {})
      .then(() => {
        setSuccess(true);
        toast.success("El recurso fue desplegado con éxito");
        getDataAfterDeploy();
      })
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  };

  const getDataAfterDeploy = () => {
    setTimeout(() => {
      setOpenSendModal(false);
      setOpenDeployModal(false);
      getEstimatesByStatus();
    }, 2000);
  };

  const handleCloseConfirmDeployModal = () => {
    setOpenDeployModal(false);
    setError(false);
    setSuccess(false);
  };

  const disableDeployButton = () => {
    return resourcesModifiedData.some(
      (resource) => resource.selected === false
    );
  };

  return (
    <>
      <CustomDialog
        open={open}
        title="Confirmación de despliegue de recursos"
        maxWidth="sm"
        handleClose={handleCloseConfirmDeployModal}
      >
        <p>¿Esta seguro que desea desplegar los siguientes recursos?</p>
        {resourcesModifiedData.map((resource) => (
          <ResourceEnvironmentData
            resource={resource}
            setSelectedResourceData={setSelectedResourceData}
            setShowVariablesModal={setShowVariablesModal}
            key={resource?.id}
            setStatusToGetVariables={setStatusToGetVariables}
          />
        ))}
        {loading ? (
          <Alert icon={false} severity="info" className="my-4">
            <div className="flex items-center gap-4">
              <Spinner type="button" />
              <p>Se esta realizando el despliegue de los recursos</p>
            </div>
          </Alert>
        ) : null}
        {success ? (
          <Alert severity="success" className="my-4">
            Los recursos fueron agregados a la cola de despliegue
          </Alert>
        ) : null}
        {error ? (
          <Alert severity="error" className="my-4">
            Error al realizar el despliegue de los recursos
          </Alert>
        ) : null}
        <div className="flex justify-end mt-4">
          {error || success || loading ? null : (
            <button
              onClick={handleDeployResources}
              disabled={disableDeployButton()}
              className="bg-brand-300 text-white px-3 min-w-[100px] py-1 rounded-md disabled:bg-gray-400"
            >
              Desplegar recursos
            </button>
          )}
        </div>
      </CustomDialog>
      {showVariablesModal ? (
        <DeployVariables
          estimateId={estimateId}
          open={showVariablesModal}
          setShowVariablesModal={setShowVariablesModal}
          selectedResourceData={selectedResourceData}
          setSelectedResourceData={setSelectedResourceData}
          resourcesModifiedData={resourcesModifiedData}
          setResourcesModifiedData={setResourcesModifiedData}
          statusToGetVariables={statusToGetVariables}
        />
      ) : null}
    </>
  );
};

const ResourceEnvironmentData = ({
  resource,
  setShowVariablesModal,
  setSelectedResourceData,
  setStatusToGetVariables,
}) => {
  const [expanded, setExpanded] = useState<boolean | string>(false);

  const handleChange =
    (panel: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
      setExpanded(isExpanded ? panel : false);
    };

  const handleVariablesButtton = () => {
    if (resource?.selected) {
      setStatusToGetVariables("update");
    } else {
      setStatusToGetVariables("get");
    }
    setShowVariablesModal(true);
    setSelectedResourceData(resource);
  };

  return (
    <Accordion
      expanded={expanded === resource?.id}
      onChange={handleChange(resource?.id)}
    >
      <AccordionSummary
        expandIcon={<ExpandMoreIcon />}
        aria-controls="panel1bh-content"
        id="panel1bh-header"
      >
        <div className="flex gap-4 justify-between items-center w-full pr-2">
          <p className="font-bold text-gray-500">
            {resource?.resourcesTypeName}
          </p>
          <button
            className={classNames(
              resource?.environment === "Desarrollo"
                ? "bg-green-200 text-green-700"
                : "bg-red-200 text-red-700",
              "px-2 py-1 rounded-md text-sm font-bold"
            )}
          >
            {resource?.environment}
          </button>
        </div>
      </AccordionSummary>
      <AccordionDetails>
        <div className="bg-slate-800 text-white px-1 py-2 flex flex-col w-full rounded-md">
          <CodeText title="Name" text={resource?.name} />
          <CodeText title="Region" text={resource?.region} />
          <CodeText title="Billing Type" text={resource?.billingType} />
          <CodeText title="Azure Name" text={resource?.azureName} />
          <CodeText title="Azure Rol" text={resource?.azureRol} />
          <CodeText title="Resource Group" text={resource?.resourcesGroup} />
          <CodeText title="Type" text={resource?.type} />
        </div>
        <div className="flex justify-between mt-4">
          <FormControlLabel
            control={
              <Switch
                checked={resource?.selected}
                inputProps={{ "aria-label": "controlled" }}
              />
            }
            label="Completado"
          />
          <Button
            variant="text"
            size="small"
            onClick={handleVariablesButtton}
            startIcon={<EditIcon fontSize="small" />}
          >
            {resource?.selected ? "Actualizar variables" : "Obtener Variables"}
          </Button>
        </div>
      </AccordionDetails>
    </Accordion>
  );
};

const CodeText = ({ title, text }) => {
  if (!text) return null;
  return (
    <code className="text-sm hover:bg-slate-700 rounded-sm px-2">
      <span className="text-xs"></span> {title}: {text}
    </code>
  );
};
