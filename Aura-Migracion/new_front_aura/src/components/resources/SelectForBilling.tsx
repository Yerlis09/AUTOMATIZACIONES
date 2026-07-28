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

export const SelectForBilling = (props: Props) => {
  const { resource, setResourcePrices } = props;
  const [loading, setLoading] = useState(false);
  const updateProductData = useResourcesStore((state) => state.updateProductData)
  const resetProductDataOnChange = useResourcesStore((state) => state.resetProductDataOnChange)
  
  useEffect(() => {
    if (!resource.type) return;
    getBillingTypes();
  }, [resource.type])

  const getBillingTypes = () => {
    setLoading(true);
    postDataWithParams(
      "/api/azurePrices/getTypes",
      {},
      {
        selectedProductName: resource.name,
        selectedRegion: resource.region,
      }
    )
      .then((data: string[]) => {        
        updateProductData(resource.id, 'billingTypeData', data)
      })
      .catch((err) => {
        console.error(err);
        toast.error("No se pudo obtener los tipos de facturacion.");
      })
      .finally(() => setLoading(false))
  }

  const handleChange = (event: SelectChangeEvent) => {
    updateProductData(resource.id, 'billingType', event.target.value as string)
    resetProductDataOnChange(resource.id, 'billing')
    setResourcePrices([])
  };

  return (
    <FormControl fullWidth size="small" disabled={!resource.type || loading}>
      <InputLabel id="billingTypeSelect">Tipo Facturación</InputLabel>
      <Select
        labelId="billingTypeSelect"
        value={resource.billingType}
        label="Tipo Facturación"
        onChange={handleChange}
      >
        {resource?.billingTypeData?.map(type => (
         <MenuItem key={type} value={type}>{type}</MenuItem>
        ))}
      </Select>
    </FormControl>
  )
}