import { useEffect, useState } from "react";
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
} from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import classNames from "classnames";
import CodeIcon from "@mui/icons-material/Code";

/* Hooks */
import useRole from "../../../hooks/useRole";

/* Components */
import TooltipIconButton from "./TooltipIconButton";
import CustomDialog from "../dialog/CustomDialog";
import { ResourceToDeployQuantity } from "../../deployCloud/ResourceToDeployQuantity";
import { DeployStatusButton } from "./DeployStatusButton";
import { ResourceLogsDialog } from "../dialog/ResourceLogsDialog";
import { ConfirmDeployDialog } from "../dialog/ConfirmDeployDialog";

/* Types */
import { ROLES } from "../../../types/loginTypes";
import { STATUS } from "../../../types/estimatesTypes";

type Props = {
  estimate: any;
  getEstimatesByStatus: () => void;
};

export const DeployCloudButton = (props: Props) => {
  const { estimate, getEstimatesByStatus } = props;
  const [openSendModal, setOpenSendModal] = useState(false);
  const [openDeployModal, setOpenDeployModal] = useState(false);
  const [openLogsModal, setOpenLogsModal] = useState(false);
  const [expanded, setExpanded] = useState<boolean | string>("dev");
  const [devResources, setDevResources] = useState([]);
  const [prodResources, setProdResources] = useState([]);
  const [selectedResource, setSelectedResource] = useState(null);

  const getEnvironmentByResource = () => {
    if (!estimate) return;
    const dev = estimate?.products
      ?.filter((resource) => resource?.environment === "Desarrollo")
      .map((res) => {
        return { ...res, selected: false };
      });
    const prod = estimate?.products
      ?.filter((resource) => resource?.environment === "Producción")
      .map((res) => {
        return { ...res, selected: false };
      });
    setDevResources(dev);
    setProdResources(prod);
  };

  useEffect(() => {
    getEnvironmentByResource();
  }, []);

  const handleChange =
    (panel: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
      setExpanded(isExpanded ? panel : false);
    };

  const { role } = useRole();

  if (
    role !== ROLES.AuraUser ||
    estimate.idStatusEstimatesCloud === STATUS.rejected ||
    estimate.idStatusEstimatesCloud === STATUS.completed ||
    estimate.idStatusEstimatesCloud === STATUS.returned ||
    estimate.idStatusEstimatesCloud === ""
  ) {
    return null;
  }

  const addResourceToDeploy = (id, environment) => {
    if (environment === "Desarrollo") {
      const updateResource = devResources.map((resource) => {
        if (resource.id === id) {
          if (resource?.selected === false) {
            return {
              ...resource,
              selected: true,
            };
          } else {
            return {
              ...resource,
              selected: false,
            };
          }
        }
        return resource;
      });
      setDevResources(updateResource);
    }
    if (environment === "Producción") {
      const updateResource = prodResources.map((resource) => {
        if (resource.id === id) {
          if (resource?.selected === false) {
            return {
              ...resource,
              selected: true,
            };
          } else {
            return {
              ...resource,
              selected: false,
            };
          }
        }
        return resource;
      });
      setProdResources(updateResource);
    }
  };

  const handleSelectAll = (environment: string) => {
    switch (environment) {
      case "Dev":
        {
          const resourcesDeployed = devResources.filter(
            (resource) => resource?.statusDeployment === "Deployed"
          );
          const resourcesNotDeployed = devResources.filter(
            (resource) => resource?.statusDeployment !== "Deployed"
          );
          const updateDevResources = resourcesNotDeployed.map((resource) => {
            return { ...resource, selected: true };
          });
          const allResources = [...resourcesDeployed, ...updateDevResources];
          setDevResources(allResources);
        }
        break;
      case "Prod":
        {
          const resourcesDeployed = prodResources.filter(
            (resource) => resource?.statusDeployment === "Deployed"
          );
          const resourcesNotDeployed = prodResources.filter(
            (resource) => resource?.statusDeployment !== "Deployed"
          );
          const updateProdResources = resourcesNotDeployed.map((resource) => {
            return { ...resource, selected: true };
          });
          const allResources = [...resourcesDeployed, ...updateProdResources];
          setProdResources(allResources);
        }
        break;
      default:
        return;
    }
  };

  // const disableSelectAllButton = (environment: string) => {
  //   switch (environment) {
  //     case "Dev": {
  //       const resourcesNotDeployed = devResources.filter(
  //         (resource) => resource?.statusDeployment !== "Deployed"
  //       );
  //       if (resourcesNotDeployed.length > 0) return false;
  //       return true;
  //     }
  //     case "Prod": {
  //       const resourcesNotDeployed = prodResources.filter(
  //         (resource) => resource?.statusDeployment !== "Deployed"
  //       );
  //       if (resourcesNotDeployed.length > 0) return false;
  //       return true;
  //     }
  //     default:
  //       return;
  //   }
  // };

  const handleDeployModal = () => {
    setOpenDeployModal(true);
  };

  const getResourcesToDeploy = () => {
    const devResourcesDeploy = devResources.filter(
      (resource) => resource.selected === true
    );
    const prodResourcesDeploy = prodResources.filter(
      (resource) => resource.selected === true
    );

    return [...devResourcesDeploy, ...prodResourcesDeploy];
  };

  const showResourceLogs = (resource) => {
    setOpenLogsModal(true);
    setSelectedResource(resource);
  };

  const handleCloseDeployModal = () => {
    setOpenSendModal(false);
  };

  return (
    <>
      <TooltipIconButton
        icon="run"
        tooltipText="Desplegar recursos"
        action={() => setOpenSendModal(true)}
      />
      <CustomDialog
        open={openSendModal}
        title="Despliegue de recursos"
        maxWidth="sm"
        handleClose={handleCloseDeployModal}
      >
        <>
          <div>
            <Accordion
              expanded={expanded === "dev"}
              onChange={handleChange("dev")}
            >
              <AccordionSummary
                expandIcon={<ExpandMoreIcon />}
                aria-controls="panel1bh-content"
                id="panel1bh-header"
              >
                <div className="flex gap-4 items-center">
                  <span className="font-bold">Ambiente de desarrollo</span>
                  <ResourceToDeployQuantity resources={devResources} />
                </div>
              </AccordionSummary>
              <AccordionDetails>
                <div className="flex justify-between items-center mb-4">
                  <p>Seleccione los recursos a desplegar</p>
                  <button
                    className="border px-3 text-sm py-1 rounded-md disabled:hover:text-black disabled:bg-gray-300 hover:bg-brand-300 hover:text-white"
                    onClick={() => handleSelectAll("Dev")}
                    // disabled={disableSelectAllButton("Dev")}
                  >
                    Seleccionar Pendientes
                  </button>
                </div>
                {devResources.map((resource) => (
                  <div
                    key={resource.id}
                    className="grid grid-cols-4 gap-4 items-center my-3"
                  >
                    <button
                      className={classNames(
                        "border cursor-pointer col-span-3 shadow-md rounded-md text-left disabled:bg-gray-100",
                        resource?.selected
                          ? "border-brand-300 border-2"
                          : "border-gray-200"
                      )}
                      onClick={() =>
                        addResourceToDeploy(resource?.id, resource?.environment)
                      }
                      // disabled={resource?.statusDeployment === "Deployed"}
                    >
                      <div className="px-3 py-2 flex gap-3 justify-between">
                        <div>
                          <p className="font-bold text-md text-gray-500">
                            {resource?.resourcesTypeName}
                          </p>
                          <p className="font-light text-sm text-gray-500">
                            {resource?.name}
                          </p>
                        </div>
                        <div>
                          {resource?.statusDeployment === "Deployed" ? (
                            <button className="bg-blue-100 text-sm py-1 px-2 rounded-md font-bold text-blue-500 min-w-[90px]">
                              Enviado
                            </button>
                          ) : (
                            <DeployStatusButton
                              status={resource?.statusDeployment}
                            />
                          )}
                        </div>
                      </div>
                    </button>
                    <div>
                      <button
                        className="text-sm bg-brand-300 text-white px-2 py-1 rounded-md w-full disabled:bg-gray-400"
                        onClick={() => showResourceLogs(resource)}
                        disabled={!resource?.statusDeployment}
                      >
                        Logs
                      </button>
                    </div>
                  </div>
                ))}
              </AccordionDetails>
            </Accordion>
            <Accordion
              expanded={expanded === "prod"}
              onChange={handleChange("prod")}
            >
              <AccordionSummary
                expandIcon={<ExpandMoreIcon />}
                aria-controls="panel1bh-content"
                id="panel1bh-header"
              >
                <div className="flex gap-4 items-center">
                  <span className="font-bold">Ambiente de producción</span>
                  <ResourceToDeployQuantity resources={prodResources} />
                </div>
              </AccordionSummary>
              <AccordionDetails>
                {prodResources.length > 0 ? (
                  <>
                    <div className="flex justify-between items-center mb-4">
                      <p>Seleccione los recursos a desplegar</p>
                      <button
                        className="border px-3 text-sm py-1 rounded-md disabled:hover:text-black disabled:bg-gray-300 hover:bg-brand-300 hover:text-white"
                        onClick={() => handleSelectAll("Prod")}
                        // disabled={disableSelectAllButton("Prod")}
                      >
                        Seleccionar Pendientes
                      </button>
                    </div>
                    {prodResources.map((resource) => (
                      <div
                        key={resource.id}
                        className="grid grid-cols-4 gap-4 items-center my-3"
                      >
                        <button
                          className={classNames(
                            "border cursor-pointer col-span-3 shadow-md rounded-md text-left disabled:bg-gray-100",
                            resource?.selected
                              ? "border-brand-300 border-2"
                              : "border-gray-200"
                          )}
                          onClick={() =>
                            addResourceToDeploy(
                              resource?.id,
                              resource?.environment
                            )
                          }
                          // disabled={resource?.statusDeployment === "Deployed"}
                        >
                          <div className="px-3 py-2 flex justify-between">
                            <div>
                              <p className="font-bold text-md text-gray-500">
                                {resource?.resourcesTypeName}
                              </p>
                              <p className="font-light text-sm text-gray-500">
                                {resource?.name}
                              </p>
                            </div>
                            <div>
                              {resource?.statusDeployment === "Deployed" ? (
                                <button className="bg-blue-100 text-sm py-1 px-2 rounded-md font-bold text-blue-500 min-w-[90px]">
                                  Enviado
                                </button>
                              ) : (
                                <DeployStatusButton
                                  status={resource?.statusDeployment}
                                />
                              )}
                            </div>
                          </div>
                        </button>
                        <div>
                          <button
                            className="text-sm bg-brand-300 text-white px-2 py-1 rounded-md w-full disabled:bg-gray-400"
                            onClick={() => showResourceLogs(resource)}
                            disabled={!resource?.statusDeployment}
                          >
                            Logs
                          </button>
                        </div>
                      </div>
                    ))}
                  </>
                ) : (
                  <Alert severity="warning">
                    El ambiente no cuenta con recursos para despliegue
                  </Alert>
                )}
              </AccordionDetails>
            </Accordion>
          </div>
          <div className="flex justify-end gap-4">
            <div className="flex justify-end mt-4">
              <button
                onClick={handleDeployModal}
                className="bg-brand-300 text-white px-3 py-1 rounded-md disabled:bg-gray-400"
                disabled={getResourcesToDeploy().length <= 0}
              >
                <div className="flex items-center gap-2">
                  <span className="text-sm">Confirmar despliegue</span>
                  <CodeIcon />
                </div>
              </button>
            </div>
          </div>
        </>
      </CustomDialog>
      {openDeployModal ? (
        <ConfirmDeployDialog
          open={openDeployModal}
          estimateId={estimate?.id}
          setOpenDeployModal={setOpenDeployModal}
          getEstimatesByStatus={getEstimatesByStatus}
          setOpenSendModal={setOpenSendModal}
          resourcesToDeploy={getResourcesToDeploy()}
        />
      ) : null}
      {openLogsModal ? (
        <ResourceLogsDialog
          openLogsModal={openLogsModal}
          setOpenLogsModal={setOpenLogsModal}
          resource={selectedResource}
          setSelectedResource={setSelectedResource}
        />
      ) : null}
    </>
  );
};
