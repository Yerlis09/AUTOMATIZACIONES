import { useEffect, useState } from "react";
import { TextField } from "@mui/material";

import { Resource } from "../../types/estimatesTypes";
import { useResourcesStore } from "../../stores";

type Props = {
  resource: Resource;
};

export const InputForAzureRol = (props: Props) => {
  const { resource } = props;

  const [azureRol, setAzureRol] = useState(resource.azureRol || "");

  const updateProductData = useResourcesStore(
    (state) => state.updateProductData
  );

  useEffect(() => {
    updateProductData(resource.id, "azureRol", azureRol);
  }, [azureRol]);

  const handleChange = (event) => {
    const { target } = event;
    setAzureRol(target.value);
  };

  const getLabel = () => {
    switch (resource?.resourcesTypeName) {
      case "Azure Database for PostgreSQL":
      case "Azure Database for MySQL":
      case "Azure SQL Database":
        return "Nombre base de datos";
      default:
        return "Azure Rol";
    }
  };

  if (
    resource?.resourcesTypeName === "Namespace (AKS u OCP)" ||
    resource?.resourcesTypeName === "Resource Group" ||
    resource?.resourcesTypeName === "App Gateway"
  )
    return null;

  return (
    <TextField
      label={getLabel()}
      size="small"
      value={azureRol}
      onChange={handleChange}
    />
  );
};
