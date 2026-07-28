import { FormControl, InputLabel, MenuItem, Select, SelectChangeEvent } from '@mui/material';

import { Resource } from '../../types/estimatesTypes';
import { useResourcesStore } from '../../stores';

type Props = {
  resource: Resource
}

export const SelectForEnvironment = (props: Props) => {
  const { resource } = props;

  const updateProductData = useResourcesStore((state) => state.updateProductData)

  const handleChange = (event: SelectChangeEvent) => {
    updateProductData(resource.id, 'environment', event.target.value as string)
  };

  const getEnvironmentData = (): string[] => {
    return ["Desarrollo", "Producción"]
  }

  return (
    <FormControl fullWidth size="small">
      <InputLabel id="environmentSelect">Ambiente</InputLabel>
      <Select
        labelId="environmentSelect"
        value={resource.environment}
        label="Ambiente"
        onChange={handleChange}
      >
        {getEnvironmentData()?.map(env => (
         <MenuItem key={env} value={env}>{env}</MenuItem>
        ))}
      </Select>
    </FormControl>
  )
}