type Status = "succeeded" | "skipped" | "failed";

const STATUS = {
  succeeded: "succeeded",
  skipped: "skipped",
  failed: "failed",
  pending: "pending",
  deployed: "Deployed",
  cancelled: "canceled",
  rejected: "rejected",
  partially: "partiallySucceeded",
  inProgress: "inProgress",
};

export const DeployStatusButton = ({ status }) => {
  const getStatus = (status: Status) => {
    switch (status) {
      case STATUS.succeeded:
        return (
          <button className="bg-green-100 text-sm py-1 px-2 rounded-md font-bold text-green-500 min-w-[90px]">
            Exitoso
          </button>
        );
      case STATUS.skipped:
        return (
          <button className="bg-yellow-100 text-sm py-1 px-2 rounded-md font-bold text-yellow-500 min-w-[90px]">
            Omitido
          </button>
        );
      case STATUS.inProgress:
        return (
          <button className="bg-yellow-100 text-sm py-1 px-2 rounded-md font-bold text-yellow-500 min-w-[90px]">
            En Progreso
          </button>
        );
      case STATUS.failed:
        return (
          <button className="bg-red-100 text-sm py-1 px-2 rounded-md font-bold text-red-500 min-w-[90px]">
            Fallido
          </button>
        );
      case STATUS.cancelled:
        return (
          <button className="bg-red-100 text-sm py-1 px-2 rounded-md font-bold text-red-500 min-w-[90px]">
            Cancelado
          </button>
        );
      case STATUS.pending:
        return (
          <button className="bg-gray-100 text-sm py-1 px-2 rounded-md font-bold text-gray-500 min-w-[90px]">
            Pendiente
          </button>
        );
      case STATUS.deployed:
        return (
          <button className="bg-blue-100 text-sm py-1 px-2 rounded-md font-bold text-blue-500 min-w-[90px]">
            Desplegado
          </button>
        );
      case STATUS.rejected:
        return (
          <button className="bg-red-100 text-sm py-1 px-2 rounded-md font-bold text-red-500 min-w-[90px]">
            Rechazado
          </button>
        );
      case STATUS.partially:
        return (
          <button className="bg-green-100 text-sm py-1 px-2 rounded-md font-bold text-green-500 min-w-[90px]">
            Parcialmente Exitoso
          </button>
        );
      default:
        return (
          <button className="bg-gray-100 text-sm py-1 px-2 rounded-md font-bold text-gray-500 min-w-[90px]">
            Pendiente
          </button>
        );
    }
  };

  return <>{getStatus(status)}</>;
};
