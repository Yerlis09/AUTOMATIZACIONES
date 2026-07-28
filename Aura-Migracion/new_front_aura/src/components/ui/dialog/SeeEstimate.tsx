import { useState } from "react";
import TooltipIconButton from "../buttons/TooltipIconButton";
import CustomDialog from "./CustomDialog";
import { ProductsViewBySelectedEstimate } from "./ProductListDialog";

const SeeEstimate = ({ estimate }) => {
  const [openModal, setOpenModal] = useState<boolean>(false);

  return (
    <>
      <TooltipIconButton
        icon="see"
        tooltipText="Ver información del estimado"
        action={() => setOpenModal(true)}
      />
      <CustomDialog
        open={openModal}
        title={estimate?.name}
        maxWidth="md"
        handleClose={() => setOpenModal(false)}
      >
        {estimate?.products.map((product) => (
          <ProductsViewBySelectedEstimate key={product.id} product={product} />
        ))}
      </CustomDialog>
    </>
  );
};
export default SeeEstimate;
