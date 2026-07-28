import { useEffect, useState } from "react";

import { postDataWithParams } from "../utils/getDataAxios";
import { Resource } from "../types/estimatesTypes";
import { toast } from "react-toastify";
import { useResourcesStore } from "../stores";

export const useResourcePrices = (resource: Resource) => {
  const [resourcePrices, setResourcePrices] = useState([]);
  const updateProductEnterpriseData = useResourcesStore((state) => state.updateProductEnterpriseData);

  useEffect(() => {
    if (!resource.billingType) return;
    getResourcePrices();
  }, [resource.billingType]);

  const getResourcePrices = () => {
    postDataWithParams(
      "/api/azurePrices/getPrices",
      {},
      {
        selectedProductName: resource.name,
        selectedRegion: resource.region,
        skuName: resource.type.split(":")[0],
        type: resource.billingType,
      },
    )
      .then((data: any) => {
        setResourcePrices(data);
        setEnterpriseData(data);
      })
      .catch((err) => {
        console.error(err);
        toast.error("No se pudo obtener los datos del producto.");
      });
  };

  const setEnterpriseData = (data) => {
    const operationalCost = data[0]?.metal?.value * 12;
    updateProductEnterpriseData(resource.id, data[0]?.enterpriseName, operationalCost, data[0]?.skuTerraform);
  };

  return [resourcePrices, setResourcePrices];
};
