import { useEffect, useState } from 'react';
import { FormControl, InputLabel, MenuItem, Select, SelectChangeEvent } from '@mui/material';

import { postDataWithParams } from '../../utils/getDataAxios';
import { Resource } from '../../types/estimatesTypes';
import { toast } from 'react-toastify';
import { useResourcesStore } from '../../stores';

type Props = {
  resource: Resource
  setResourcePrices: any;
}

export const SelectForName = (props: Props) => {
  const { resource, setResourcePrices } = props;
  const [loading, setLoading] = useState(false);
  const updateProductData = useResourcesStore((state) => state.updateProductData)
  const resetProductDataOnChange = useResourcesStore((state) => state.resetProductDataOnChange)
  
  useEffect(() => {
    if (!resource.region || !resource.environment) return;
    getNames();
  }, [resource.region, resource.environment])

  const getNames = () => {
    setLoading(true)
    postDataWithParams(
      "/api/azurePrices/productNames",
      {},
      {
        selectedRegion: resource.region,
        id: resource.idResourceType,
        environment: resource.environment,
      }
    )
      .then((data: any) => {
        updateProductData(resource.id, 'namesData', data)
      })
      .catch((err) => {
        console.error(err);
        toast.error("No se pudo obtener los Nombres.");
      })
      .finally(() => setLoading(false))
  }

  const handleChange = (event: SelectChangeEvent) => {
    updateProductData(resource.id, 'name', event.target.value as string)
    if (!resource.type) return;
    resetProductDataOnChange(resource.id, 'name')
    setResourcePrices([])
  };

  return (
    <FormControl fullWidth size="small" disabled={!resource.region || !resource.environment || loading}>
      <InputLabel id="nameSelect">Nombre</InputLabel>
      <Select
        labelId="nameSelect"
        value={resource.name}
        label="Nombre"
        onChange={handleChange}
      >
        {resource.namesData?.map(name => (
         <MenuItem key={name} value={name}>{name}</MenuItem>
        ))}
      </Select>
    </FormControl>
  )
}