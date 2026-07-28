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

const RESOURCE_NAME = {
  azureDbPostgresQl: 'Azure Database for PostgreSQL'
}

export const SelectForRegion = (props: Props) => {
  const { resource, setResourcePrices } = props;
  const [loading, setLoading] = useState(false);
  const updateProductData = useResourcesStore((state) => state.updateProductData)
  const resetProductDataOnChange = useResourcesStore((state) => state.resetProductDataOnChange)
  
  useEffect(() => {
    getRegions();    
  }, [])

  const getRegions = () => {
    setLoading(true);
    postDataWithParams(
      "/api/azurePrices/regionNew",
      {},
      { id: resource.idResourceType }
    )
      .then((data: string[]) => {
        updateProductData(resource.id, 'regionData', data)
      })
      .catch((err) => {
        console.error(err);
        toast.error("No se pudo obtener la Región.");
      })
      .finally(() => setLoading(false))
  }

  const handleChange = (event: SelectChangeEvent) => {
    updateProductData(resource.id, 'region', event.target.value as string)
    if (resource?.resourcesTypeName === RESOURCE_NAME.azureDbPostgresQl) {
      getStoragePriceData(event.target.value as string)
    }
    if (!resource.name) return;
    resetProductDataOnChange(resource.id, 'region')
    setResourcePrices([])
  };

  const getStoragePriceData = (region: string) => {
    postDataWithParams(
      "/api/azurePrices/obtainStorageDB",
      {},
      { resourceId: resource.idResourceType, region }
    )
      .then((data: string[]) => {
        updateProductData(resource.id, 'storageData', data)
      })
      .catch(() => {
        toast.error("No se pudo obtener la información del Storage");
      })
      .finally(() => setLoading(false))
  }

  if (resource?.resourcesTypeName === "App Gateway") return null;

  return (
    <FormControl fullWidth size="small" disabled={!resource.environment || loading}>
      <InputLabel id="regionSelect">Región</InputLabel>
      <Select
        labelId="regionSelect"
        value={resource.region}
        label="Región"
        onChange={handleChange}
      >
        {resource?.regionData?.map(region => (
         <MenuItem key={region} value={region}>{region}</MenuItem>
        ))}
      </Select>
    </FormControl>
  )
}