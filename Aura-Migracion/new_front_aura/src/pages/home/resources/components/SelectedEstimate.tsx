import { useState } from "react";
import { toast } from "react-toastify";
import { Alert } from "@mui/material";
import Accordion from "@mui/material/Accordion";
import AccordionSummary from "@mui/material/AccordionSummary";
import AccordionDetails from "@mui/material/AccordionDetails";
import classNames from "classnames";

/* Components */
import Consumption from "./Consumption";
import Reservation from "./Reservation";
import IconButton from "../../../../components/ui/buttons/IconButton";
import { InputForKsNamespace } from "../../../../components/resources/InputForKsNamespace";
import { SelectForRegion } from "../../../../components/resources/SelectForRegion";
import { SelectForEnvironment } from "../../../../components/resources/SelectForEnvironment";
import { InputForAzureRol } from "../../../../components/resources/InputForAzureRol";
import { InputForResourceGroup } from "../../../../components/resources/InputForResourceGroup";
import { InputForAzureName } from "../../../../components/resources/InputForAzureName";
import { SelectForName } from "../../../../components/resources/SelectForName";
import { SelectForType } from "../../../../components/resources/SelectForType";
import { SelectForBilling } from "../../../../components/resources/SelectForBilling";
import { InputForDnsName } from "../../../../components/resources/InputForDnsName";
import { SelectForAccessGateway } from "../../../../components/resources/SelectForAccessGateway";
import { SelectForKsType } from "../../../../components/resources/SelectForKsType";

/* Icons */
import DeleteOutlineOutlinedIcon from "@mui/icons-material/DeleteOutlineOutlined";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";

/* Types */
import { Resource } from "../../../../types/estimatesTypes";

/* Utils */
import { formatPriceToCOP } from "../../../../utils/formatPrice";
import { useResourcePrices } from "../../../../hooks/useResourcePrices";
import { useResourcesStore } from "../../../../stores";
import { InputForPathGateway } from "../../../../components/resources/InputForPathGateway";

type Props = {
  resource: Resource;
};

const AZURE_TYPE = "Azure";

const SelectedEstimate = (props: Props) => {
  const { resource } = props;
  const removeProduct = useResourcesStore((state) => state.removeProduct);

  const [expanded, setExpanded] = useState(true);

  const [resourcePrices, setResourcePrices] = useResourcePrices(resource);

  const handleRemoveProduct = (id: string, name: string) => {
    removeProduct(id);
    toast.info(`El recurso ${name} fue eliminado del estimado.`);
  };  

  const getTotalWithExtraData = () => {
    if (resource?.storageData) {
      return resource?.total + resource?.storagePrice;
    }
    return resource?.total;
  };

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
          <p className="text-xl font-bold text-gray-400">
            Recurso: {resource?.resourcesTypeName}
          </p>
          <div className="flex gap-4 pr-4">
            <IconButton
              onClick={() =>
                handleRemoveProduct(resource?.id, resource?.resourcesTypeName)
              }
              icon={<DeleteOutlineOutlinedIcon />}
              variant="onlyIcon"
            />
          </div>
        </div>
      </AccordionSummary>
      <AccordionDetails>
        <div
          className={classNames(
            resource?.site === AZURE_TYPE ? "grid grid-cols-4 gap-4" : "flex"
          )}
        >
          <SelectForEnvironment resource={resource} />
          {resource?.site === AZURE_TYPE ? (
            <>
              <InputForAzureRol resource={resource} />
              <InputForResourceGroup resource={resource} />
              <InputForAzureName resource={resource} />
              <InputForDnsName resource={resource} />
            </>
          ) : null}
        </div>
        <div className="mt-4 grid grid-cols-4 gap-4">
          {resource?.resourcesTypeName !== "App Gateway" ? (
            <>
              <SelectForRegion
                resource={resource}
                setResourcePrices={setResourcePrices}
              />
              <SelectForName
                resource={resource}
                setResourcePrices={setResourcePrices}
              />
              <SelectForType
                resource={resource}
                setResourcePrices={setResourcePrices}
              />
              <SelectForBilling
                resource={resource}
                setResourcePrices={setResourcePrices}
              />
            </>
          ) : (
            <>
              <SelectForAccessGateway resource={resource} />
              <InputForPathGateway resource={resource} />
            </>
          )}
        </div>
        {resource?.resourcesTypeName === "Azure Database for PostgreSQL" ||
        resource?.resourcesTypeName === "Storage Account" ? (
          <div className="mt-4 grid grid-cols-4 gap-4 items-center">
            <SelectForKsType resource={resource} />
            <InputForKsNamespace resource={resource} />
          </div>
        ) : null}
        <div className="mt-8">
          {resourcePrices.length <= 0 ? (
            resource?.resourcesTypeName === "Resource Group" ||
            resource?.resourcesTypeName === "App Gateway" ? null : (
              <Alert severity="info">
                Rellena todos los campos para mostrar información de
                facturación.
              </Alert>
            )
          ) : resource.billingType === "Reservation" ? (
            <Reservation resource={resource} productData={resourcePrices} />
          ) : (
            <Consumption
              resource={resource}
              productData={resourcePrices[0] ?? []}
            />
          )}
        </div>
        <div className="mt-4 flex flex-col items-end">
          {resource?.resourcesTypeName === "Resource Group" ||
          resource?.resourcesTypeName === "App Gateway" ? null : (
            <>
              <Costs
                title="Costo de infraestructura anual"
                total={resource.infraCost}
              />
              <Costs
                title="Costo de operación anual"
                total={resource.operationCost}
              />
              <Costs title="Total" total={getTotalWithExtraData()} />
            </>
          )}
        </div>
      </AccordionDetails>
    </Accordion>
  );
};

const Costs = ({ title, total }) => {
  return (
    <p className="text-xl font-semibold text-gray-400">
      {title} <span className="mx-2 text-blue-300 font-bold">=</span>
      {formatPriceToCOP(total) || 0} COP
    </p>
  );
};

export default SelectedEstimate;
