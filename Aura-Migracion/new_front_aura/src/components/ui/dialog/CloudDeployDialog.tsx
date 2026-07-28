import { useState } from "react";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
  Button,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
} from "@mui/material";

/* Components */
import CustomDialog from "./CustomDialog";

/* Store */
import { useCloudStore } from "../../../stores/cloud/cloud.store";

/* Types */
import { Product } from "../../../types/estimatesTypes";

const CloudDeployDialog = () => {
  const developmentResources = useCloudStore(
    (state) => state.developmentResources
  );
  const productionResources = useCloudStore(
    (state) => state.productionResources
  );
  const openModalResources = useCloudStore((state) => state.modalResources);
  const openDeployDialog = useCloudStore((state) => state.openDeployDialog)
  const resetResources = useCloudStore((state) => state.reset);

  return (
    <CustomDialog
      maxWidth="md"
      open={openModalResources}
      title="Recursos a desplegar"
      handleClose={resetResources}
    >
      {developmentResources.length > 0 ? (
        <AccordionTable
          title="Ambiente de Desarrollo"
          resources={developmentResources}
          canDeploy={true}
          deployFn={openDeployDialog}
        />
      ) : (
        <Alert severity="info">
          El estimado seleccionado no cuenta con recursos asociados para el
          ambiente de Desarrollo
        </Alert>
      )}
      {productionResources.length > 0 ? (
        <AccordionTable
          title="Ambiente de Producción"
          resources={productionResources}
          canDeploy={false}
          deployFn={openDeployDialog}
        />
      ) : (
        <Alert severity="info">
          El estimado seleccionado no cuenta con recursos asociados para el
          ambiente de Producción
        </Alert>
      )}
    </CustomDialog>
  );
};

type AccordionTableProps = {
  title: string;
  resources: Product[];
  canDeploy: boolean;
  deployFn: () => void;
};

const AccordionTable = (props: AccordionTableProps) => {
  const { title, resources, canDeploy, deployFn } = props;
  const [expanded, setExpanded] = useState(true);

  return (
    <Accordion
      aria-expanded
      expanded={expanded}
      onChange={() => setExpanded(!expanded)}
    >
      <AccordionSummary
        expandIcon={<ExpandMoreIcon />}
        aria-controls="panel1a-content"
        id="panel1a-header"
      >
        <div className="w-full flex justify-between">
          <p className="text-xl font-bold text-gray-400">{title}</p>
        </div>
      </AccordionSummary>
      <AccordionDetails>
        <Table sx={{ minWidth: 650 }} aria-label="simple table">
          <TableHead>
            <TableRow>
              <TableCell className="font-bold text-gray-500">Tipo</TableCell>
              <TableCell className="font-bold text-gray-500">Nombre</TableCell>
              <TableCell className="font-bold text-gray-500">Región</TableCell>
              <TableCell className="font-bold text-gray-500">Sitio</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {resources.map((resource) => (
              <TableRow
                sx={{ "&:last-child td, &:last-child th": { border: 0 } }}
                key={resource.id}
              >
                <TableCell>{resource.resourcesTypeName}</TableCell>
                <TableCell>{resource.name}</TableCell>
                <TableCell>{resource.region}</TableCell>
                <TableCell>{resource.site}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
        {!canDeploy && (
          <div className="mt-4">
            <Alert severity="info">
              Es necesario desplegar el ambiente de Desarrollo antes de proceder
              a Producción
            </Alert>
          </div>
        )}
        <div className="mt-6">
          <Button className='w-full bg-blue-300 disabled:bg-gray-200' onClick={deployFn} variant='contained' disabled={!canDeploy}>Desplegar</Button>
        </div>
      </AccordionDetails>
    </Accordion>
  );
};

export default CloudDeployDialog;
