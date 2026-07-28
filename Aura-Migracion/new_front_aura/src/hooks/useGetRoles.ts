import { useEffect, useState } from "react";
import { toast } from "react-toastify";
import { postDataWithParams } from "../utils/getDataAxios";

export type Role = {
  idRole: number;
  role: string;
  groupDa: string;
};

export const useGetRoles = () => {
  const [loading, setLoading] = useState(false);
  const [roles, setRoles] = useState([]);

  useEffect(() => {
    getRoles();
  }, []);

  const getRoles = () => {
    setLoading(true);
    postDataWithParams("/api/roles/getAllRoles", {}, {})
      .then((data: Role[]) => {
        const dataSorted = data.sort((a, b) => a.idRole - b.idRole);
        setRoles(dataSorted);
      })
      .catch(() => {
        toast.error("Error al obtener los roles");
      })
      .finally(() => setLoading(false));
  };

  return { roles, loading, getRoles };
};
