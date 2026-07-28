import { useEffect, useState } from "react";
import { toast } from "react-toastify";

import { postDataWithParams } from "../utils/getDataAxios";

export type Cell = {
  idCell: number | string;
  idTeam: IDTeam;
  cellName: string;
};

export type IDTeam = {
  idTeam: number;
  teamName: string;
};

export const useCell = () => {
  const [cells, setCells] = useState<Cell[]>([]);
  const [status, setStatus] = useState({
    loading: false,
    error: false,
  });

  useEffect(() => {
    getData();
  }, []);

  const getData = () => {
    setStatus((prev) => ({ ...prev, loading: true }));
    postDataWithParams("/api/listTeams/allCells", {}, {})
      .catch(() => {
      .finally(() => setStatus((prev) => ({ ...prev, loading: false })));
  };

  return { cells, loading: status.loading, error: status.error, getData };
};
