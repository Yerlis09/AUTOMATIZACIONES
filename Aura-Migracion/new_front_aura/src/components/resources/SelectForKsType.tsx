import { FormControl, InputLabel, MenuItem, Select, SelectChangeEvent } from '@mui/material';

import { Resource } from '../../types/estimatesTypes';
import { useResourcesStore } from '../../stores';

type Props = {
  resource: Resource
}

const TYPES = ['aks', 'ocp']

export const SelectForKsType = (props: Props) => {
  const { resource } = props;
  const updateProductData = useResourcesStore((state) => state.updateProductData)

  const handleChange = (event: SelectChangeEvent) => {
    updateProductData(resource.id, 'resourceK8sType', event.target.value as string)
  };

  return (
    <FormControl fullWidth size="small">
      <InputLabel id="nameSelect">K8S Type</InputLabel>
      <Select
        labelId="typeK8s"
        value={resource?.resourceK8sType}
        label="K8S Type"
        onChange={handleChange}
      >
        {TYPES.map(name => (
         <MenuItem key={name} value={name}>{name}</MenuItem>
        ))}
      </Select>
    </FormControl>
  )
}