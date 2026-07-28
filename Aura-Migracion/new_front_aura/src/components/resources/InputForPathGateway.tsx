import { TextField } from "@mui/material";

import { Resource } from "../../types/estimatesTypes";
import { useResourcesStore } from "../../stores";
import { useEffect, useState } from "react";

type Props = {
  resource: Resource;
};

export const InputForPathGateway = (props: Props) => {
  const { resource } = props;
  const [pathGateway, setPathGateway] = useState(resource?.pathGateway || "/");

  const updateProductData = useResourcesStore(
    (state) => state.updateProductData
  );

  useEffect(() => {
    updateProductData(resource.id, "pathGateway", pathGateway);
  }, [pathGateway]);

  const handleChange = (event) => {
    const { target } = event;
    setPathGateway(target.value);
  };

  const getErrorForResourceGroup = () => {
    const notError = { status: false, message: null };
    if (!pathGateway) return notError;
    const pattern = /^\/.*/;
    if (!pattern.test(pathGateway))
      return { status: true, message: "Debe iniciar con '/'" };
    return notError;
  };

  return (
    <TextField
      error={getErrorForResourceGroup().status}
      label="Path: /"
      size="small"
      value={pathGateway}
      onChange={handleChange}
      helperText={getErrorForResourceGroup().message}
    />
  );
};
