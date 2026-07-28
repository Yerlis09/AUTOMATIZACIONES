import { useEffect, useState } from "react";
import { TextField } from "@mui/material";

import { Resource } from "../../types/estimatesTypes";
import { useResourcesStore } from "../../stores";

type Props = {
  resource: Resource;
};

export const InputForResourceGroup = (props: Props) => {
  const { resource } = props;
  const [resourceGroup, setResourceGroup] = useState(
    resource.resourcesGroup || ""
  );

  const updateProductData = useResourcesStore(
    (state) => state.updateProductData
  );

  useEffect(() => {
    updateProductData(resource.id, "resourcesGroup", resourceGroup);
  }, [resourceGroup]);

  const handleChange = (event) => {
    const { target } = event;
    setResourceGroup(target.value);
  };

  if (
    resource?.resourcesTypeName === "Namespace (AKS u OCP)" ||
    resource?.resourcesTypeName === "Resource Group" ||
    resource?.resourcesTypeName === "App Gateway"
  )
    return null;

  return (
    <TextField
      label="Grupo de recursos"
      size="small"
      value={resourceGroup}
      onChange={handleChange}
    />
  );
};
