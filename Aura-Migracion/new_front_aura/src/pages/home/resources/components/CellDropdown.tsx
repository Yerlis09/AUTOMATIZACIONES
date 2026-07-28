import {
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  SelectChangeEvent,
} from "@mui/material";

/* Hooks */
import { useCell } from "../../../../hooks/useCell";

/* Store */
import { useResourcesFormStore } from "../../../../stores";

export const CellDropdown = () => {
  const { cells, loading } = useCell();

  const cellId = useResourcesFormStore((state) => state.cellId);
  const updateCellAndTeam = useResourcesFormStore((state) => state.updateCellAndTeam);

  const handleChange = (event: SelectChangeEvent) => {
    const { target } = event;

    const trainByCell = cells?.filter(
      (cell) => cell.idCell === target.value
    );

    updateCellAndTeam(target.value, `${trainByCell[0]?.idTeam?.idTeam}`)
  };

  return (
    <FormControl fullWidth size="small">
      <InputLabel id="cellLabelId">Célula</InputLabel>
      <Select
        labelId="cellLabelId"
        value={cellId}
        label="Célula"
        onChange={handleChange}
        disabled={loading}
      >
        {cells?.map((value) => (
          <MenuItem key={value.idCell} value={value.idCell}>
            {value.cellName}
          </MenuItem>
        ))}
      </Select>
    </FormControl>
  );
};
