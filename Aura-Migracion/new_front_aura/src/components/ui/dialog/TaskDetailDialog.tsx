import { useEffect, useState } from "react";
import { Alert, Card } from "@mui/material";
import { toast } from "react-toastify";

/* Components */
import CustomDialog from "./CustomDialog";
import Spinner from "../spinner/Spinner";
import { DeployStatusButton } from "../buttons/DeployStatusButton";

/* Utils */
import { postDataWithParams } from "../../../utils/getDataAxios";

type Props = {
  openTaskDetailDialog: boolean;
  selectedTaskData: any;
  setOpenTaskDetailDialog: (status: boolean) => void;
  setSelectedTaskData: (task: any) => void;
  tasksData: any;
  resource: any;
};

export const TaskDetailDialog = (props: Props) => {
  const {
    openTaskDetailDialog,
    selectedTaskData,
    setOpenTaskDetailDialog,
    setSelectedTaskData,
    tasksData,
    resource,
  } = props;
  const [loading, setLoading] = useState(true);
  const [logData, setLogData] = useState(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    getResourceTaskData();
    return () => {
      setSelectedTaskData(null);
      setLogData(null);
      setError(null);
    };
  }, []);

  const getResourceTaskData = () => {
    if (!tasksData?.releaseId || !resource?.environmentId)
      return toast.error(
        "El recurso no cuenta con releaseId y/o environmentId"
      );
    postDataWithParams(
      "/api/cli/obtainLogsRelease",
      {},
      {
        releaseId: tasksData?.releaseId,
        environmentId: resource?.environmentId,
        pipelineId: tasksData?.pipelineId,
        tasksId: selectedTaskData?.id,
      }
    )
      .then((res) => setLogData(res))
      .catch(() => {
        setError(true);
        toast.error("Error al obtener los logs del recurso");
      })
      .finally(() => setLoading(false));
  };

  const handleCloseModal = () => {
    setOpenTaskDetailDialog(false);
  };

  return (
    <CustomDialog
      open={openTaskDetailDialog}
      title="Detalle de tarea"
      maxWidth="lg"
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
          <Card className="p-3 mb-3 flex justify-between items-center">
            <p className="font-bold">
              Task:{" "}
              <span className="text-gray-500 bg-gray-100 px-3 py-1 ml-2 rounded-md">
                {selectedTaskData?.name}
              </span>
            </p>
            <div>
              <DeployStatusButton status={selectedTaskData?.status} />
            </div>
          </Card>
          {selectedTaskData?.issues?.length > 0 ? (
            <>
              <div className="border-b mb-4 mt-4">
                <p className="font-bold text-xl mb-2 ml-1">
                  Reporte de despliegue
                </p>
              </div>
              {selectedTaskData?.issues?.map((issue) => (
                <Alert
                  key={issue?.data?.logFileLineNumber}
                  severity={
                    issue?.issueType === "Warning" ? "warning" : "error"
                  }
                  className="my-3"
                >
                  {issue.message}
                </Alert>
              ))}
            </>
          ) : null}
          <div className="border-b mb-4 mt-4">
            <p className="font-bold text-xl mb-2 ml-1">Logs</p>
          </div>
          {error ? (
            <Alert severity="error">
              Error al obtener los logs del recurso
            </Alert>
          ) : (
            <div className="bg-slate-800 p-3 rounded-md max-h-[450px] overflow-auto">
              <code className="text-white">{logData}</code>
            </div>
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
  );
};
