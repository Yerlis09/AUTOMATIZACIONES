import { useEffect, useRef, useState } from "react";
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Card,
} from "@mui/material";
import { toast } from "react-toastify";
import { Alert } from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";

/* Types */
import { Resource } from "../../../types/estimatesTypes";

/* Components */
import CustomDialog from "./CustomDialog";
import { DeployStatusButton } from "../buttons/DeployStatusButton";
import { TaskDetailDialog } from "./TaskDetailDialog";
import Spinner from "../spinner/Spinner";

/* Utils */
import { postDataWithParams } from "../../../utils/getDataAxios";

type Props = {
  openLogsModal: boolean;
  resource: Resource;
  setOpenLogsModal: (status: boolean) => void;
  setSelectedResource: (resource: null | Resource) => void;
};

export const ResourceLogsDialog = (props: Props) => {
  const { setOpenLogsModal, openLogsModal, resource, setSelectedResource } =
    props;
  const [expanded, setExpanded] = useState<boolean | string>(false);
  const [openTaskDetailDialog, setOpenTaskDetailDialog] = useState(false);
  const [selectedTaskData, setSelectedTaskData] = useState(null);
  const [tasksData, setTasksData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadingInterval, setLoadingInterval] = useState(false);

  const intervalIdRef = useRef(null);

  const [ApiProgress, setApiProgress] = useState<null | string>("inProgress");

  useEffect(() => {
    getResourceTaskData();
    intervalIdRef.current = setInterval(() => {
      getResourceTaskData();
    }, 5000);
    return () => {
      setLoadingInterval(false);
      clearInterval(intervalIdRef.current);
    };
  }, []);

  useEffect(() => {
    if (ApiProgress !== "inProgress") {
      setLoadingInterval(false);
      clearInterval(intervalIdRef.current);
    }
  }, [ApiProgress]);

  const getResourceTaskData = () => {
    if (!resource?.releaseId || !resource?.environmentId)
      return toast.error(
        "El recurso no cuenta con releaseId y/o environmentId"
      );
    postDataWithParams(
      "/api/cli/obtainTasksRelease",
      {},
      {
        releaseId: resource?.releaseId,
        environmentId: resource?.environmentId,
      }
    )
      .then((res: any) => {
        if (res.status === "inProgress") {
          setLoadingInterval(true);
        }
        setApiProgress(res?.status);
        setTasksData(res);
      })
      .catch((err) => console.log(err))
      .finally(() => setLoading(false));
  };

  const handleCloseModal = () => {
    setOpenLogsModal(false);
    setSelectedResource(null);
    setExpanded(false);
  };

  const handleChange =
    (panel: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
      setExpanded(isExpanded ? panel : false);
    };

  const showTaskDetail = (task) => {
    setOpenTaskDetailDialog(true);
    setSelectedTaskData(task);
  };

  return (
    <>
      <CustomDialog
        open={openLogsModal}
        title="Logs"
        maxWidth="md"
        handleClose={handleCloseModal}
      >
        {loading ? (
          <div className="flex items-center flex-col gap-4 py-6">
            <Spinner />
            <p className="font-bold text-lg">
              Se esta cargando la información de la tarea...
            </p>
          </div>
        ) : (
          <div>
            <Card className="p-3 mb-3 flex justify-between">
              <div>
                <p className="font-bold">
                  Recurso:{" "}
                  <span className="text-gray-500 font-light ml-2">
                    {resource?.resourcesTypeName}
                  </span>
                </p>
                <p className="font-bold mt-1">
                  Tipo:{" "}
                  <span className="text-gray-500 font-light ml-2">
                    {resource?.type}
                  </span>
                </p>
              </div>
              <div>
                <DeployStatusButton status={tasksData?.status} />
              </div>
            </Card>
            <div className="border-b mb-4 mt-4 flex items-center justify-between pb-2">
              <p className="font-bold text-xl ml-1">Deploy Tasks</p>
              {loadingInterval ? (
                <div className="flex gap-4">
                  <p className="font-bold">Obteniendo las tareas</p>
                  <Spinner type="button" />
                </div>
              ) : null}
            </div>
            {tasksData?.tasks?.length > 0 ? (
              tasksData?.tasks?.map((task) => (
                <Accordion
                  expanded={expanded === `${task?.id}-${task?.name}`}
                  onChange={handleChange(`${task?.id}-${task?.name}`)}
                  key={`${task?.id}-${task?.name}`}
                >
                  <AccordionSummary
                    expandIcon={<ExpandMoreIcon />}
                    aria-controls="panel1bh-content"
                    id="panel1bh-header"
                  >
                    <div className="flex items-center justify-between w-full gap-4 pr-3">
                      <span className="font-bold">{task?.name}</span>
                      <DeployStatusButton status={task?.status} />
                    </div>
                  </AccordionSummary>
                  <AccordionDetails className="flex justify-between">
                    <div>
                      <p className="font-bold text-sm">
                        Fecha de Inicio:{" "}
                        <span className="text-gray-500 font-light ml-2">
                          {task?.dateStarted}
                        </span>
                      </p>
                      <p className="font-bold text-sm">
                        Fecha de Fin:{" "}
                        <span className="text-gray-500 font-light ml-2">
                          {task?.dateEnded}
                        </span>
                      </p>
                    </div>
                    <div>
                      <button
                        className="bg-brand-300 px-3 py-1 text-white rounded-md"
                        onClick={() => showTaskDetail(task)}
                      >
                        Ver detalle de tarea
                      </button>
                    </div>
                  </AccordionDetails>
                </Accordion>
              ))
            ) : (
              <Alert severity="info">
                El recurso no cuenta con tareas de despliegue
              </Alert>
            )}
          </div>
        )}
        <div className="flex justify-end mt-4">
          <button
            onClick={handleCloseModal}
            className="bg-brand-300 text-white px-3 min-w-[100px] py-1 rounded-md disabled:bg-gray-400"
          >
            Cerrar
          </button>
        </div>
      </CustomDialog>
      {openTaskDetailDialog ? (
        <TaskDetailDialog
          openTaskDetailDialog={openTaskDetailDialog}
          setOpenTaskDetailDialog={setOpenTaskDetailDialog}
          selectedTaskData={selectedTaskData}
          setSelectedTaskData={setSelectedTaskData}
          tasksData={tasksData}
          resource={resource}
        />
      ) : null}
    </>
  );
};
