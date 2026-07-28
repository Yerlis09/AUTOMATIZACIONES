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

export const SelectForType = (props: Props) => {
  const { resource, setResourcePrices } = props;
  const [loading, setLoading] = useState(false);
  const updateProductData = useResourcesStore((state) => state.updateProductData)
  const resetProductDataOnChange = useResourcesStore((state) => state.resetProductDataOnChange)
  
  useEffect(() => {
    if (!resource.name) return;
    getTypes();
  }, [resource.name])

  const getTypes = () => {
    setLoading(true);
    postDataWithParams(
      "/api/azurePrices/getArmSkuNames",
      {},
      {
        selectedRegion: resource.region,
        selectedProductName: resource.name,
        idResourceType: resource.idResourceType,
      }
    )
      .then((data: string[]) => {
        updateProductData(resource.id, 'typeData', data)
      })
      .catch((err) => {
        console.error(err);
        toast.error("No se pudo obtener los Tipos.");
      })
      .finally(() => setLoading(false))
  }

  const handleChange = (event: SelectChangeEvent) => {
    updateProductData(resource.id, 'type', event.target.value as string)
    if (!resource.billingType) return;
    resetProductDataOnChange(resource.id, 'type')
    setResourcePrices([])
  };

  return (
    <FormControl fullWidth size="small" disabled={!resource.name || loading}>
      <InputLabel id="typeSelect">Tipo</InputLabel>
      <Select
        labelId="typeSelect"
        value={resource.type}
        label="Tipo"
        onChange={handleChange}
      >
        {resource?.typeData?.map(type => (
         <MenuItem key={type} value={type}>{type}</MenuItem>
        ))}
      </Select>
    </FormControl>
  )
}