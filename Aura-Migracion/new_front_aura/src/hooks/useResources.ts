import { useEffect, useState } from "react";
import { toast } from "react-toastify";

import { useResourcesStore } from "../stores";
import { postDataWithParams } from "../utils/getDataAxios";

export const useResources = () => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);

  const selectedCategory = useResourcesStore((state) => state.selectedCategory);

  useEffect(() => {
    getProductsByCategory();
  }, [selectedCategory]);

  const getProductsByCategory = () => {
    setLoading(true);
    postDataWithParams(`/api/resourceTypeList/${selectedCategory}`)
      .then((res: any) => {
        setProducts(res?.serviceResponse);
      })
      .catch(() => {
        setError(true);
        toast.error("No se obtuvieron los productos.");
      })
      .finally(() => setLoading(false));
  };

  return { products, loading, error };
};
