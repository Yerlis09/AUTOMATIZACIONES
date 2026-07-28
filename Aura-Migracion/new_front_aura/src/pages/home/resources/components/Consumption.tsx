import { useEffect, useState } from "react";
import CloseRoundedIcon from "@mui/icons-material/CloseRounded";

/* Components */
import Input from "../../../../components/ui/inputs/Input";

/* Utils */
import { formatPriceToCOP } from "../../../../utils/formatPrice";

/* Hooks */
import { useResourcesStore } from "../../../../stores";

const TRM = 4300;

const Consumption = ({ productData, resource }) => {
  const [monthlyCost, setMonthlyCost] = useState(0);

  const updateProductData = useResourcesStore(
    (state) => state.updateProductData
  );
  const updateProductInfraAndTotal = useResourcesStore(
    (state) => state.updateProductInfraAndTotal
  );

  useEffect(() => {
    updateProductData(resource.id, "total", resource.operationCost);
  }, []);

  useEffect(() => {
    updateProductInfraAndTotal(
      resource.id,
      getMontlyPrice() * 12,
      monthlyCost * 12 + resource.operationCost
    );
    setMonthlyCost(getMontlyPrice());
  }, [resource?.quantity, monthlyCost]);

  const getMontlyPrice = () => {
    if (!resource?.quantity) {
      return 0;
    }
    if (
      productData.serviceName === "Sendgrid" ||
      productData.serviceName === "Storage" ||
      productData.serviceName === "Secret Desarrollo" ||
      productData.serviceName === "Secret Producción"
    ) {
      return resource?.quantity * productData?.unitPrice * TRM;
    }
    return resource?.quantity * 730 * productData?.unitPrice * TRM;
  };

  const handleQuantity = (event: any) => {
    const { target } = event;
    if (target.value < 0) return;
    updateProductData(resource.id, "quantity", target.value);
  };

  if (resource?.resourcesTypeName === 'Resource Group') return null;

  return (
    <>
      <div className="flex gap-6 items-end">
        <div>
          <p className="text-gray-400 flex-none">Cantidad</p>
          <Input
            value={resource.quantity}
            onChange={handleQuantity}
            type="number"
          />
        </div>
        <div className="flex mb-1">
          <CloseRoundedIcon className="w-5" />
          {productData.serviceName === "Sendgrid" ||
          productData.serviceName === "Storage" ||
          productData.serviceName === "Secret Desarrollo" ||
          productData.serviceName === "Secret Producción" ? null : (
            <p className="font-bold ml-3">730 horas</p>
          )}
        </div>
        <div>
          <p className="text-gray-400 flex-none">Costo Unitario</p>
          <Input
            value={productData.unitPrice}
            disabled={true}
            onChange={(e) => console.log(e)}
          />
        </div>
        <div>
          <p className="text-gray-400 flex-none ml-14">Costo Mensual</p>
          <div className="flex items-center gap-6">
            <p className="font-bold">COP</p>
            <Input
              value={formatPriceToCOP(monthlyCost)}
              disabled={true}
              onChange={(e) => console.log(e)}
            />
          </div>
        </div>
      </div>
      {resource?.storageData ? (
        <InputForDatabasePg resource={resource} />
      ) : null}
    </>
  );
};

const InputForDatabasePg = ({ resource }) => {
  const [quantity, setQuantity] = useState(32);
  const updateProductData = useResourcesStore(
    (state) => state.updateProductData
  );

  useEffect(() => {
    updateProductData(resource.id, "storagePrice", getTotalForStorage());
  }, [quantity])
  
  const handleChangeQuantity = (event: any) => {
    const { target } = event;
    if (target.value < 0) return;
    setQuantity(target.value)
  };

  const getTotalForStorage = () => {    
    return quantity * resource?.storageData?.unitPrice * TRM
  }

  return (
    <div className="flex gap-6 items-end mt-4">
      <div>
        <p className="text-gray-400 flex-none">Cantidad de Gb</p>
        <Input value={quantity} onChange={(e) => handleChangeQuantity(e)} type="number" />
      </div>
      <div className="flex mb-1">
        <CloseRoundedIcon className="w-5" />
      </div>
      <div>
        <p className="text-gray-400 flex-none">Costo Unitario</p>
        <Input
          value={resource?.storageData?.unitPrice}
          disabled={true}
          onChange={(e) => handleChangeQuantity(e)}
        />
      </div>
      <div>
        <p className="text-gray-400 flex-none ml-14">Costo Total</p>
        <div className="flex items-center gap-6">
          <p className="font-bold">USD</p>
          <Input
            value={formatPriceToCOP(getTotalForStorage())}
            disabled={true}
            onChange={(e) => console.log(e)}
          />
        </div>
      </div>
    </div>
  );
};

export default Consumption;
