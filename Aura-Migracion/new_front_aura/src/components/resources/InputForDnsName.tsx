import { TextField } from "@mui/material";

import { Resource } from "../../types/estimatesTypes";
import { useResourcesStore } from "../../stores";
import { useEffect, useState } from "react";

type Props = {
  resource: Resource;
};

export const InputForDnsName = (props: Props) => {
  const { resource } = props;
  const [dnsNameGw, setDnsNameGw] = useState(resource?.dnsNameGateway || "");

  const updateProductData = useResourcesStore(
    (state) => state.updateProductData
  );

  useEffect(() => {
    updateProductData(resource.id, "dnsNameGateway", dnsNameGw);
  }, [dnsNameGw]);

  const handleChange = (event) => {
    const { target } = event;
    setDnsNameGw(target.value);
  };

  if (resource?.resourcesTypeName !== "App Gateway") return null;

  return (
    <div className='flex col-span-2 items-end ml-4'>
      <TextField
        label='Nombre DNS *'
        size="small"
        value={dnsNameGw}
        onChange={handleChange}
        variant='standard'
      />
      <p className='text-lg'>.telefonicawebsite.co</p>
    </div>
  );
};
