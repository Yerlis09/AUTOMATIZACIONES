import { TextField } from "@mui/material";

import { Resource } from "../../types/estimatesTypes";
import { useResourcesStore } from "../../stores";
import { useEffect, useState } from "react";

type Props = {
  resource: Resource;
};

export const InputForAzureName = (props: Props) => {
  const { resource } = props;
  const [azureName, setAzureName] = useState(resource.azureName || "");

  const updateProductData = useResourcesStore(
    (state) => state.updateProductData
  );

  useEffect(() => {
    updateProductData(resource.id, "azureName", azureName);
  }, [azureName]);

  const handleChange = (event) => {
    const { target } = event;
    setAzureName(target.value);
  };

  const getLabel = () => {
    switch (resource?.resourcesTypeName) {
      case "Azure Database for PostgreSQL":
      case "Azure Database for MySQL":
      case "Azure SQL Database":
        return "Nombre Azure (Prefix)";
      default:
        return "Nombre Azure";
    }
  };

  if (resource?.resourcesTypeName === "App Gateway") return null;

  return (
    <TextField
      label={getLabel()}
      size="small"
      value={azureName}
      onChange={handleChange}
    />
  );
};
