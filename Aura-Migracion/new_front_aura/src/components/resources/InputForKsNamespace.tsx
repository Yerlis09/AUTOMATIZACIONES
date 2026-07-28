import { useEffect, useState } from "react";
import { TextField } from "@mui/material";

import { Resource } from "../../types/estimatesTypes";
import { useResourcesStore } from "../../stores";

type Props = {
  resource: Resource;
};

export const InputForKsNamespace = (props: Props) => {
  const { resource } = props;
  const [ksNamespace, setKsNamespace] = useState(
    resource?.namespaceK8sName || ""
  );

  const updateProductData = useResourcesStore(
    (state) => state.updateProductData
  );

  useEffect(() => {
    updateProductData(resource.id, "namespaceK8sName", ksNamespace);
  }, [ksNamespace]);

  const handleChange = (event) => {
    const { target } = event;
    setKsNamespace(target.value);
  };

  return (
    <TextField
      label="K8S Namespace"
      size="small"
      value={ksNamespace}
      onChange={handleChange}
    />
  );
};
