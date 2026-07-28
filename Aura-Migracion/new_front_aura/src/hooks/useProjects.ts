import { useEffect, useState } from "react";
import { toast } from "react-toastify";

import { useResourcesFormStore } from "../stores";
import { postDataWithParams } from "../utils/getDataAxios";

export const useProjects = () => {
  const [projects, setProjects] = useState([]);
  const [status, setStatus] = useState({
    loading: false,
    error: false,
  });

  const cellId = useResourcesFormStore((state) => state.cellId);

  useEffect(() => {
    if (!cellId) return;
    getProjects();
  }, [cellId]);

  const getProjects = () => {
    setStatus((prev) => ({ ...prev, loading: true }));
    postDataWithParams("/api/listTeams/projectsByCells", {}, { idCells: cellId })
      .then((data: string[]) => setProjects(data))
      .catch(() => {
        setStatus((prev) => ({ ...prev, error: true }));
        toast.error("Error al obtener los proyectos");
      })
      .finally(() => setStatus((prev) => ({ ...prev, loading: false })));
  };

  return { projects, loading: status.loading };
};
