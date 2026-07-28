import { FormControl, InputLabel, MenuItem, Select, SelectChangeEvent } from '@mui/material';

import { Resource } from '../../types/estimatesTypes';
import { useResourcesStore } from '../../stores';

type Props = {
  resource: Resource
}

const ACCESSTYPE = ['Public', 'Private']

export const SelectForAccessGateway = (props: Props) => {
  const { resource } = props;
  const updateProductData = useResourcesStore((state) => state.updateProductData)

  const handleChange = (event: SelectChangeEvent) => {
    updateProductData(resource.id, 'accessGateway', event.target.value as string)
  };

  return (
    <FormControl fullWidth size="small">
      <InputLabel id="nameSelect">Acceso *</InputLabel>
      <Select
        labelId="typeK8s"
        value={resource?.accessGateway}
        label="Acceso *"
        onChange={handleChange}
      >
        {ACCESSTYPE.map(name => (
         <MenuItem key={name} value={name}>{name}</MenuItem>
        ))}
      </Select>
    </FormControl>
  )
}