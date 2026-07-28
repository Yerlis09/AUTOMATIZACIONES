import { useEffect, useState } from "react";
import { toast } from "react-toastify";

import { useResourcesFormStore, useResourcesStore } from "../stores";
import { postDataWithParams } from "../utils/getDataAxios";
import useRole from "./useRole";
import { ROLES } from "../types/loginTypes";
import { STATUS } from "../types/estimatesTypes";

export const useEstimates = () => {
  const [estimates, setEstimates] = useState([]);
  const [loading, setLoading] = useState(false);

  const { email, role } = useRole();

  const cellId = useResourcesFormStore((state) => state.cellId);
  const selectedProject = useResourcesFormStore((state) => state.selectExistingProject);
  const updateNotifications = useResourcesStore((state) => state.updateNotifications);

  useEffect(() => {
    if (role === ROLES.AuraUser) return;
    setEstimatesByRole();
    getNotificationsForEstimate();
  }, []);

  useEffect(() => {
    if (role === ROLES.AuraTec) return;
    updateNotifications(getNotificationsForEstimate());
  }, [estimates]);
  useEffect(() => {
  }, [selectedProject]);

  const setEstimatesByRole = () => {
    switch (role) {
      case ROLES.AuraUser:
        if (!selectedProject) return;
        return getEstimatesByProject();
      case ROLES.AuraTec:
        return getEstimatesByEmail();
      default:
        return [];
    }
  };

  const getEstimatesByProject = () => {
    setLoading(true);
    postDataWithParams(
      "/api/listTeams/getEstimatesByProjectAndCell",
      {},
      {
        projectName: selectedProject,
        idCell: cellId,
      },
    )
      .then((res: any) => {
        setEstimates(res);
        toast.success("Estimados obtenidos con exito.");
      })
      .catch(() => {
        toast.error("Error al obtener los estimados");
      })
      .finally(() => setLoading(false));
  };

  const getEstimatesByEmail = () => {
    setLoading(true);
    postDataWithParams(
      "/api/listTeams/estimatesByEmail",
      {},
      {
        email,
      },
    )
      .then((res: any) => {
        setEstimates(res);
      })
      .catch(() => {
        toast.error("Error al obtener los estimados.");
      })
      .finally(() => setLoading(false));
  };

  const getEstimatesByStatus = () => {
    setLoading(true);
    postDataWithParams("/api/listTeams/estimatesByStatusCloud", {}, {})
      .then((res: any) => {
        setEstimates(res);
      })
      .catch(() => {
        toast.error("Error al obtener los estimados.");
      })
      .finally(() => setLoading(false));
  };

  const getNotificationsForEstimate = () => {
    switch (role) {
      case ROLES.AuraUser: {
        const filteredEstimatesForCloud = estimates.filter(
          (estimate) => estimate.idStatusEstimatesCloud === STATUS.deployPending,
        );
        return {
          total: filteredEstimatesForCloud.length,
          estimates: filteredEstimatesForCloud,
        };
      }
      case ROLES.AuraTec: {
        const filteredEstimatesForPO = estimates.filter(
          (estimate) => estimate.idStatusEstimatesPo === STATUS.budgetPending,
        );
        return {
          total: filteredEstimatesForPO.length,
          estimates: filteredEstimatesForPO,
        };
      }
      default:
        return {
          total: 0,
          estimates: [],
        };
    }
  };

  return { estimates, getEstimatesByProject, getEstimatesByEmail, getEstimatesByStatus, setEstimates, loading };
};
