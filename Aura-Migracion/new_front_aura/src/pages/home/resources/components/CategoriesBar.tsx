import { useState, useEffect } from "react";
import classNames from "classnames";
import Alert from "@mui/material/Alert";
import { toast } from "react-toastify";

/* Components */
import Spinner from "../../../../components/ui/spinner/Spinner";

/* Utils */
import { postDataWithParams } from "../../../../utils/getDataAxios";

/* Store */
import { useResourcesStore } from "../../../../stores";

export const CategoriesBar = () => {
  const [categories, setCategories] = useState([]);
  const [error, setError] = useState(false);

  const selectedCategory = useResourcesStore((state) => state.selectedCategory);
  const updateSelectedCategory = useResourcesStore((state) => state.updateSelectedCategory);

  useEffect(() => {
    getCategories();
  }, []);

  const getCategories = () => {
    postDataWithParams("/api/categoryList")
      .then((res: any) => setCategories(res?.serviceResponse))
      .catch(() => {
        toast.error("No se obtuvieron las categorias.");
        setError(true);
      });
  };

  if (error)
    return <Alert severity="error">No se encontraron las categorias</Alert>;

  if (categories.length <= 0) return <Spinner />;

  return (
    <div className="flex flex-col gap-1">
      {categories
        .sort((a, b) => a.id - b.id)
        .map((category) => (
          <button
            key={category.id}
            className={classNames(
              "text-left py-2 px-4 rounded text-white",
              selectedCategory === category.id
                ? "bg-brand-300 font-semibold "
                : "bg-gray-600"
            )}
            onClick={() => updateSelectedCategory(category.id)}
          >
            {category.categoryName}
          </button>
        ))}
    </div>
  );
};