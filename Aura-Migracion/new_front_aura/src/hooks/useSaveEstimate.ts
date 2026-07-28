import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import axios from "axios";

import { useResourcesFormStore, useResourcesStore } from "../stores";
import useRole from "./useRole";
import { sendEmail, sendEmailUpdate } from "../pages/home/resources/services/savedEstimate";
import { validateLinkGlpi } from "../utils/regexValidations";

export const useSaveEstimate = () => {
  const [loading, setLoading] = useState(false);

  const role = useRole();
  const estimates = useResourcesStore((state) => state.estimates);
  const cellId = useResourcesFormStore((state) => state.cellId);
  const teamId = useResourcesFormStore((state) => state.teamId);
  const projectName = useResourcesFormStore((state) => state.projectName);
  const userName = useResourcesFormStore((state) => state.userName);
  const email = useResourcesFormStore((state) => state.email);
  const linkGLPI = useResourcesFormStore((state) => state.linkGLPI);
  const navigate = useNavigate();

  const disabledButton = () => {
    return !cellId || !teamId || !projectName || !userName || !email || !linkGLPI;
  };

  const noNamePresentOnEstimates = () => {
    let nameEmpty = false;
    estimates.forEach((estimate) => {
      if (!estimate.name) {
        nameEmpty = true;
      }
    });
    return nameEmpty;
  };

  const getSupremeTotal = (devTotals, prodTotals, resources): number => {
    let resourceStorageSupremeTotal = 0;
    resources.forEach((resource) => {
      if (!resource?.storagePrice) return;
      resourceStorageSupremeTotal += resource.storagePrice;
    });
    const devSupremeTotal =
      devTotals?.capexTotal + devTotals?.operationTotal + devTotals?.opexTotal + devTotals?.transversalCost;
    const prodSupremeTotal =
      prodTotals?.capexTotal + prodTotals?.operationTotal + prodTotals?.opexTotal + prodTotals?.transversalCost;
    return devSupremeTotal + prodSupremeTotal + resourceStorageSupremeTotal;
  };

  const saveNewEstimate = () => {
    const encryptedLinkGlpi = btoa(linkGLPI);
    const estimateFullData = estimates.map((estimate) => {
      const { id, ...restOfEstimate } = estimate;
      const productToSend = estimate.products?.map((product) => {
        const {
          idCategory,
          idResourcesType,
          billingTypeData,
          namesData,
          regionData,
          typeData,
          storageData,
          ...restOfProduct
        } = product;
        return restOfProduct;
      });
      return {
        ...restOfEstimate,
        cellId: cellId,
        teamId: teamId,
        projectName: projectName,
        userName: userName,
        email: email,
        linkGLPI: encryptedLinkGlpi,
        products: productToSend,
        userCreate: role?.user || "",
        emailArchitect: role?.email,
        supremeTotal: parseFloat(getSupremeTotal(estimate.costDev, estimate.costProd, estimate?.products).toFixed(2)),
      };
    });
    if (validateLinkGlpi(linkGLPI)) {
      return toast.error("Ingrese un Link GLPI valido.");
    }
    setLoading(true);
    axios
      .post("/api/listTeams/create", estimateFullData)
      .then((response) => {
        const id = response?.data?.message.split(":");
        sendEmail(email, userName, id[1]);
        navigateToEstimate();
        toast.success("Estimado creado con exito.");
      })
      .catch((err) => {
        toast.error(err?.response?.data?.message || "Error al crear el estimado.");
      })
      .finally(() => setLoading(false));
  };

  const updateEstimate = () => {
    const encryptedLinkGlpi = btoa(linkGLPI);
    const estimateUpdateFullData = estimates.map((estimate) => {
      const productToSend = estimate.products?.map((product) => {
        const {
          idCategory,
          idResourcesType,
          billingTypeData,
          namesData,
          regionData,
          typeData,
          storageData,
          ...restOfProduct
        } = product;
        return restOfProduct;
      });
      return {
        ...estimate,
        teamId: teamId,
        cellId: cellId,
        projectName: projectName,
        userName: userName,
        email: email,
        linkGLPI: encryptedLinkGlpi,
        products: productToSend,
        userModify: role?.user || "",
        supremeTotal: parseFloat(getSupremeTotal(estimate.costDev, estimate.costProd, estimate?.products).toFixed(2)),
      };
    });
    setLoading(true);
    axios
      .put("/api/listTeams/actualizar", estimateUpdateFullData)
      .then(() => {
        toast.success("Estimado actualizado con exito.");
        sendEmailUpdate(estimateUpdateFullData[0].id, email);
        navigateToEstimate();
      })
      .catch(() => {
        toast.error("Ocurrio un error al actualizar el estimado");
      })
      .finally(() => setLoading(false));
  };

  const navigateToEstimate = () => {
    const queryParams = new URLSearchParams({
      cellId: cellId,
      projectName: projectName,
    });
    const url = `/dashboard/estimates?${queryParams.toString()}`;
    navigate(url);
  };

  return {
    disabledButton,
    noNamePresentOnEstimates,
    saveNewEstimate,
    updateEstimate,
    loading,
  };
};
