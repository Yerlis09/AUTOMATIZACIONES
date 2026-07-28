import { useState } from "react";
import { Button, TextField } from "@mui/material";
import AddIcon from "@mui/icons-material/Add";

/* Utils */
import { CellDropdown } from "./CellDropdown";
import { validateLinkGlpi } from "../../../../utils/regexValidations";

/* Store */
import { useResourcesFormStore } from "../../../../stores";
import { ProjectDropdown } from "./ProjectDropdown";

const MainForm = () => {
  const [linkGlpiError, setLinkGlpiError] = useState(false);
  const [projectStatus, setProjectStatus] = useState(false);

  const userName = useResourcesFormStore((state) => state.userName);
  const updateUserName = useResourcesFormStore((state) => state.updateUserName);
  const projectName = useResourcesFormStore((state) => state.projectName);
  const updateProjectName = useResourcesFormStore(
    (state) => state.updateProjectName
  );
  const email = useResourcesFormStore((state) => state.email);
  const updateEmail = useResourcesFormStore((state) => state.updateEmail);
  const linkGLPI = useResourcesFormStore((state) => state.linkGLPI);
  const updateLinkGLPI = useResourcesFormStore((state) => state.updateLinkGLPI);

  const handleChangeLinkGlpi = (value) => {
    updateLinkGLPI(value);
    setLinkGlpiError(validateLinkGlpi(value));
  };  

  return (
    <div className="py-2 grid grid-cols-2 gap-4">
      <CellDropdown />
      <div className="grid grid-cols-4 gap-4">
        {projectStatus ? (
          <div className="col-span-3">
            <ProjectDropdown fromResource={true} />
          </div>
        ) : (
          <TextField
            className="col-span-3"
            label="Ingresa el nombre del proyecto"
            variant="outlined"
            value={projectName}
            onChange={(e) => updateProjectName(e.target.value)}
            size="small"
          />
        )}
        <div className="flex">
          {projectStatus ? (
            <Button startIcon={<AddIcon />} onClick={() => setProjectStatus(false)}>Crear</Button>
            ) : (
            <Button onClick={() => setProjectStatus(true)}>Seleccionar</Button>
          )}
        </div>
      </div>
      <TextField
        label="Ingresa el nombre del PO"
        variant="outlined"
        value={userName}
        onChange={(e) => updateUserName(e.target.value)}
        size="small"
      />
      <TextField
        label="Ingresa el correo del PO"
        variant="outlined"
        value={email}
        onChange={(e) => updateEmail(e.target.value)}
        size="small"
      />
      <div className="flex flex-col w-full">
        <TextField
          error={linkGlpiError}
          helperText={
            linkGlpiError ? "El link GLPI debe iniciar por 'https://'" : null
          }
          label="Ingresa el link GLPI"
          variant="outlined"
          value={linkGLPI}
          onChange={(e) => handleChangeLinkGlpi(e.target.value)}
          size="small"
        />
      </div>
    </div>
  );
};

export default MainForm;
