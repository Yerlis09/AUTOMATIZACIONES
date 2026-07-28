import { useEffect } from "react";

/* Store */
import { useResourcesFormStore, useResourcesStore } from "../stores";

/* Hooks */
import { useQueryParams } from "./useQueryParams";

/* Utils */
import { postDataWithParams } from "../utils/getDataAxios";
import { Estimate } from "../types/estimatesTypes";
import { toast } from "react-toastify";

export const useUpdateEstimate = () => {
  const { queryParams } = useQueryParams();
  const updatingStatus = useResourcesStore((state) => state.updatingStatus);
  const setUpdatingEstimate = useResourcesStore((state) => state.setUpdatingEstimate);
  const updateActiveEstimate = useResourcesStore((state) => state.updateActiveEstimate);

  const setDataOnUpdate = useResourcesFormStore((state) => state.setDataOnUpdate);

  useEffect(() => {
    if (!updatingStatus || !queryParams?.id) return;
    estimateToUpdate();
  }, []);

  const estimateToUpdate = () => {
    postDataWithParams(
      "/api/listTeams/estimateById",
      {},
      {
        idEstimates: queryParams.id,
      },
    )
      .then((res: any) => {
        setUpdatingEstimate(res);
        updateActiveEstimate(res.id);
        modifyMainFormWithData(res);
      })
      .catch(() => {
        toast.error(`Error al obtener el estimado con id ${queryParams?.id}`);
      });
  };

  const getLinkToConsult = (link: string): string => {
    const validateEncryption = /^(http:\/\/|https:\/\/)/i;
    if (validateEncryption.test(link)) return link;

    return atob(link);
  };

  const modifyMainFormWithData = (estimate: Estimate) => {
    if (!estimate) return;
    const formData = {
      cellId: estimate?.cellId,
      teamId: estimate?.teamId,
      projectName: estimate?.projectName,
      userName: estimate?.userName,
      email: estimate?.email,
      linkGLPI: getLinkToConsult(estimate?.linkGLPI),
    };
    setDataOnUpdate(formData);
  };
};
