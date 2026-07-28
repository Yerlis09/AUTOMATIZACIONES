import { useEffect, useState } from "react";
import {
  FormControl,
  FormControlLabel,
  Radio,
  RadioGroup,
} from "@mui/material";

/* Components */
import Input from "../../../../components/ui/inputs/Input";

/* Utils */
import { formatPriceToCOP } from "../../../../utils/formatPrice";
import { useResourcesStore } from '../../../../stores';

const TRM = 4300;

const Reservation = ({
  productData,
  resource,
}) => {
  const [termValue, setTermValue] = useState("0");

  const updateProductData = useResourcesStore(
    (state) => state.updateProductData
  );
  const updateProductInfraAndTotal = useResourcesStore(
    (state) => state.updateProductInfraAndTotal
  );
  
  useEffect(() => {
    updateProductData(resource.id, "total", resource.operationCost);
    if (resource?.total > 0) {
      getTermValue()
    }
  }, [])
  
  useEffect(() => {
    updateProductInfraAndTotal(resource.id, getCopValue(), getTotal())
  }, [termValue]);

  const getCopValue = () => {
    return parseFloat(termValue) * TRM;
  };

  const getTotal = () => {
    return parseFloat(termValue) * TRM + resource.operationCost
  }

  const allReservationItems = productData?.map((item) => ({
    id: item.id,
    reservationTerm: item.reservationTerm,
    unitPrice: item.unitPrice,
    currencyCode: item.currencyCode,
  }));

  const getTermValue = () => {
    const usdValue = resource?.infraCost / 4300;
    const selectedItem = allReservationItems.filter(
      (item) => item.unitPrice === usdValue
    );
    if (selectedItem.length > 0) {
      setTermValue(selectedItem[0].unitPrice);
    }
  };

  const handleChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setTermValue((event.target as HTMLInputElement).value);
  };

  return (
    <div className="flex gap-6">
      <FormControl>
        <RadioGroup value={termValue} onChange={handleChange}>
          {allReservationItems?.map((element) => (
            <div
              key={element.id}
              className="flex gap-3 mt-5 justify-center items-center"
            >
              <FormControlLabel
                key={element.id}
                value={element.unitPrice}
                control={<Radio />}
                label={`Reserva ${element.reservationTerm}`}
              />
              <p className="font-bold">USD</p>
              <Input
                value={element.unitPrice}
                disabled={true}
                onChange={(e) => console.log(e)}
              />
              <div className="flex items-center gap-3">
                <p className="font-bold">COP</p>
                <Input
                  value={formatPriceToCOP(element.unitPrice * TRM)}
                  disabled={true}
                  onChange={(e) => console.log(e)}
                />
              </div>
            </div>
          ))}
        </RadioGroup>
      </FormControl>
    </div>
  );
};

export default Reservation;
