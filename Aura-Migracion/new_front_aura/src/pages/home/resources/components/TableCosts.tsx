import { useEffect, useState } from "react";
import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from "@mui/material";
import Paper from "@mui/material/Paper";

/* Store */
import { useResourcesStore } from "../../../../stores";

/* Utils */
import { formatPriceToCOP } from "../../../../utils/formatPrice";

/* Types */
import { Estimate, Resource } from "../../../../types/estimatesTypes";

function createData(
  name: string,
  trasversal: number,
  capex: number,
  opex: number,
  operation: number
) {
  return { name, trasversal, capex, opex, operation };
}

function createColumns(
  name: string,
  position: "left" | "right" | "center" | "inherit" | "justify"
) {
  return { name, position };
}

type Props = {
  activeEstimateData: Estimate;
};

const TableCosts = (props: Props) => {
  const { activeEstimateData } = props;  

  const [supremeTotalValue, setSupremeTotalValue] = useState(0);

  const updateEstimateTotals = useResourcesStore(
    (state) => state.updateEstimateTotals
  );

  useEffect(() => {
    addNewTotalsToContext()
  }, [supremeTotalValue]) 

  useEffect(() => {
    if (supremeTotalValue !== getUltimateTotals().supremeTotal) {
      setSupremeTotalValue(getUltimateTotals().supremeTotal);
    }
  }, [activeEstimateData?.products]);

  const getEnvironmentCostsData = (data: Resource[]) => {
    let operationTotal = 0;
    let capexTotal = 0;
    let opexTotal = 0;
    for (const item of data) {
      operationTotal += item.operationCost;
      if (item?.enterpriseName === "opEx") {
        opexTotal += item?.infraCost;
      }
      if (item?.enterpriseName === "capEx") capexTotal += item?.infraCost;
    }
    return {
      operationTotal,
      capexTotal,
      opexTotal,
    };
  };

  const getDevTotals = () => {
    const devItems = activeEstimateData?.products?.filter(
      (items) => items.environment === "Desarrollo"
    );
    const { operationTotal, opexTotal, capexTotal } =
      getEnvironmentCostsData(devItems);
    const updatedDevTotals = {
      ...activeEstimateData.costDev,
      operationTotal,
      opexTotal,
      capexTotal,
    };
    return updatedDevTotals;
  };

  const getProdTotals = () => {
    const prodItems = activeEstimateData?.products?.filter(
      (items) => items.environment === "Producción"
    );
    const { operationTotal, opexTotal, capexTotal } =
      getEnvironmentCostsData(prodItems);
    const updatedProdTotals = {
      ...activeEstimateData.costProd,
      operationTotal,
      opexTotal,
      capexTotal,
    };
    return updatedProdTotals;
  };

  const getTransversalTotal = () => {
    const transversalTotal =
      activeEstimateData?.costDev?.transversalCost +
      activeEstimateData?.costProd?.transversalCost;
    return transversalTotal;
  };

  const getUltimateTotals = () => {    
    let resourceStorageSupremeTotal = 0;
    activeEstimateData?.products.forEach(resource => {
      if (!resource?.storagePrice) return;
      resourceStorageSupremeTotal += resource.storagePrice;
    });    
    const operationFullTotal =
      getDevTotals()?.operationTotal + getProdTotals()?.operationTotal;
    const capexFullTotal =
      getDevTotals()?.capexTotal + getProdTotals()?.capexTotal;
    const opexFullTotal =
      getDevTotals()?.opexTotal + getProdTotals()?.opexTotal;
    const supremeTotal =
      operationFullTotal +
      capexFullTotal +
      opexFullTotal +
      resourceStorageSupremeTotal +
      getTransversalTotal();
    return {
      operationTotal: operationFullTotal,
      capexTotal: capexFullTotal,
      opexTotal: opexFullTotal,
      supremeTotal,
    };
  };

  const columns = [
    createColumns("Ambiente", "left"),
    createColumns("Costo Transversal", "right"),
    createColumns("Capex", "right"),
    createColumns("Opex", "right"),
    createColumns("Operación", "right"),
  ];

  const rows = [
    createData(
      "Desarrollo",
      formatPriceToCOP(activeEstimateData?.costDev?.transversalCost),
      formatPriceToCOP(getDevTotals()?.capexTotal),
      formatPriceToCOP(getDevTotals()?.opexTotal),
      formatPriceToCOP(getDevTotals().operationTotal)
    ),
    createData(
      "Producción",
      formatPriceToCOP(activeEstimateData?.costProd?.transversalCost),
      formatPriceToCOP(getProdTotals()?.capexTotal),
      formatPriceToCOP(getProdTotals()?.opexTotal),
      formatPriceToCOP(getProdTotals()?.operationTotal)
    ),
    createData(
      "Total",
      formatPriceToCOP(getTransversalTotal()),
      formatPriceToCOP(getUltimateTotals().capexTotal),
      formatPriceToCOP(getUltimateTotals().opexTotal),
      formatPriceToCOP(getUltimateTotals().operationTotal)
    ),
  ];

  const addNewTotalsToContext = () => {
    const devEstimateTotals = { ...getDevTotals() };
    const prodEstimateTotals = {
      ...getProdTotals(),
    };
    updateEstimateTotals(activeEstimateData.id, devEstimateTotals, prodEstimateTotals, supremeTotalValue);
  };

  return (
    <div className="flex justify-between gap-14">
      <TableContainer component={Paper}>
        <Table sx={{ minWidth: 650 }} aria-label="simple table">
          <TableHead>
            <TableRow>
              {columns.map((column) => (
                <TableCell
                  className="font-bold"
                  key={column.name}
                  align={column.position}
                >
                  {column.name}
                </TableCell>
              ))}
            </TableRow>
          </TableHead>
          <TableBody>
            {rows.map((row) => (
              <TableRow
                key={row.name}
                sx={{ "&:last-child td, &:last-child th": { border: 0 } }}
              >
                <TableCell component="th" scope="row" className="font-bold">
                  {row.name}
                </TableCell>
                <TableCell align="right">{row.trasversal}</TableCell>
                <TableCell align="right">{row.capex}</TableCell>
                <TableCell align="right">{row.opex}</TableCell>
                <TableCell align="right">{row.operation}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
      <div className="self-end px-3 py-2 rounded-lg shadow-md min-w-[220px] flex justify-center">
        <p className="text-xl font-semibold text-gray-400 ">
          Total por estimado{" "}
          <span className="mx-2 text-blue-300 font-bold">=</span>
          {formatPriceToCOP(getUltimateTotals().supremeTotal)}
        </p>
      </div>
    </div>
  );
};

export default TableCosts;
