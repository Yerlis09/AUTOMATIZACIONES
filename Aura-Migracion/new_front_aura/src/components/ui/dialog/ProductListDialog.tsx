import { useState } from "react";
import { Accordion, AccordionDetails, AccordionSummary, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow } from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";

/* Utils */
import { formatPriceToCOP } from "../../../utils/formatPrice";

export const ProductsViewBySelectedEstimate = ({ product }) => {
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
            <p className="text-xl font-bold text-gray-600">
              Recurso: <span className="ml-2 font-normal">{product?.name}</span>
            </p>
          </div>
        </AccordionSummary>
        <AccordionDetails>
          <TableContainer component={Paper}>
            <Table sx={{ minWidth: 650 }} aria-label="simple table">
              <TableHead>
                <TableRow>
                  <TableCell className="font-bold text-gray-500">
                    Región
                  </TableCell>
                  <TableCell className="font-bold text-gray-500">Tipo</TableCell>
                  <TableCell className="font-bold text-gray-500">
                    Tipo de Facturación
                  </TableCell>
                  {product.azureRol && (
                    <TableCell className="font-bold text-gray-500">
                      Azure Rol
                    </TableCell>
                  )}
                  {product.azureRol && (
                    <TableCell className="font-bold text-gray-500">
                      Azure Name
                    </TableCell>
                  )}
                  {product.azureRol && (
                    <TableCell className="font-bold text-gray-500">
                      Grupo de Recursos
                    </TableCell>
                  )}
                  <TableCell className="font-bold text-gray-500">Total</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                <TableRow
                  sx={{ "&:last-child td, &:last-child th": { border: 0 } }}
                >
                  <TableCell>{product.region}</TableCell>
                  <TableCell>{product.type}</TableCell>
                  <TableCell>{product.billingType}</TableCell>
                  {product.azureRol && <TableCell>{product.azureRol}</TableCell>}
                  {product.azureName && (
                    <TableCell>{product.azureName}</TableCell>
                  )}
                  {product.resourcesGroup && (
                    <TableCell>{product.resourcesGroup}</TableCell>
                  )}
                  <TableCell>{formatPriceToCOP(product.total)}</TableCell>
                </TableRow>
              </TableBody>
            </Table>
          </TableContainer>
        </AccordionDetails>
      </Accordion>
    );
  };