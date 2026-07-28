import { FormControl, InputLabel, MenuItem, Select, SelectChangeEvent } from "@mui/material";

import { useResourcesFormStore } from "../../../../stores";
import { useProjects } from '../../../../hooks/useProjects';

export const ProjectDropdown = ({fromResource = false}) => {
  const { projects, loading } = useProjects()

  const cellId = useResourcesFormStore((state) => state.cellId);
  const selectedProject = useResourcesFormStore((state) => state.selectExistingProject);
  const projectName = useResourcesFormStore((state) => state.projectName);
  const updateSelectedProject = useResourcesFormStore((state) => state.updateSelectedProject);  
  const updateProjectName = useResourcesFormStore(
    (state) => state.updateProjectName
  );
  
  const handleMainForm = (
    event: SelectChangeEvent
  ) => {
    const { target } = event;
    fromResource ? updateProjectName(target.value) : updateSelectedProject(target.value);
  };

  return (
    <FormControl fullWidth size="small">
      <InputLabel id="cellLabelId">Proyecto</InputLabel>
      <Select
        labelId="cellLabelId"
        value={fromResource ? projectName : selectedProject}
        label="Proyecto"
        onChange={(e) => handleMainForm(e)}
        disabled={!cellId || loading}
      >
        {projects?.map((value) => (
          <MenuItem key={value} value={value}>
            {value}
          </MenuItem>
        ))}
      </Select>
    </FormControl>
  );
};
