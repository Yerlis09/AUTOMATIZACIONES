import { useEffect, useState } from "react";
import { toast } from "react-toastify";

import { postDataWithParams } from "../utils/getDataAxios";

export const useTrains = () => {
  const [trains, setTrains] = useState([]);
  const [status, setStatus] = useState({
    loading: false,
    error: false,
  });

  useEffect(() => {
    getData();
  }, []);

  const getData = () => {
    setStatus((prev) => ({ ...prev, loading: true }));
    postDataWithParams("/api/listTeams/getTeams", {}, {})
      .then((data: any) => setTrains(data?.serviceResponse))
      .catch(() => {
        setStatus((prev) => ({ ...prev, error: true }));
        toast.error("Error al obtener los trenes");
      })
      .finally(() => setStatus((prev) => ({ ...prev, loading: false })));
  };

  return { trains, loading: status.loading, error: status.error, getData };
};
