export const formatPriceToCOP = (price) => {
  if (!price) return 0;
  return price.toLocaleString("es-CO", {
    style: "currency",
    currency: "COP",
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  });
};
