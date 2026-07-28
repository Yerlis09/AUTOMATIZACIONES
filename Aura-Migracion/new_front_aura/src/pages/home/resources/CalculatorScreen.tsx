import { useState, useEffect } from "react";
import { toast } from "react-toastify";
import classNames from "classnames";
import Alert from "@mui/material/Alert";

/* Components */
import Budget from "./components/Budget";
import Input from "../../../components/ui/inputs/Input";
import { CategoriesBar } from "./components/CategoriesBar";
import CustomBox from "../../../components/ui/box/CustomBox";
import MainForm from "./components/MainForm";
import Spinner from "../../../components/ui/spinner/Spinner";
import Card from "../../../components/ui/card/Card";

/* Custom Hooks */
import useInput from "../../../hooks/useInput";
import { useResources } from '../../../hooks/useResources';

/* Types */
import { Resource } from "../../../types/estimatesTypes";

/* Utils */
import { useResourcesFormStore, useResourcesStore } from '../../../stores'; 
import { handleResourceToAdd } from '../../../utils/selectedResource';

const CalculatorScreen = () => {
  const [activateSearch, setActivateSearch] = useState<boolean>(false);
  const { products, loading, error } = useResources();
  const reset = useResourcesFormStore((state) => state.reset);
  const resetResourcesState = useResourcesStore((state) => state.reset);

  const addProductToEstimate = useResourcesStore((state) => state.addProductToEstimate);
  
  const inputSearch = useInput("");

  useEffect(() => {
    return () => {
      reset()
      resetResourcesState()
    }
  }, [])
  
  useEffect(() => {
    if (inputSearch.value === "") {
      setActivateSearch(false);
    }
    if (activateSearch) return;
    if (inputSearch.value) {
      setActivateSearch(true);
    }
  }, [inputSearch.value]);

  const handleInputIcon = () => {
    inputSearch.clearInput();
    setActivateSearch(false);
  };

  const handleSelectedProduct = (resourceToAdd: Resource) => {    
    const resource = handleResourceToAdd(resourceToAdd)
    addProductToEstimate(resource);
    toast.success(
      `Recurso ${resource.resourcesTypeName} agregado con éxito al estimado`
    );
  };

  return (
    <div className="py-6">
      <Card>
        <MainForm />
      </Card>

      <Card className='mt-6'>
        <CustomTabMessage text="Selecciona un recurso para incluirlo en tu estimado." />
        <div className="min-h-[500px]">
          <Input
            hasIcon={true}
            placeholder="Buscar recurso"
            onIconClicked={handleInputIcon}
            {...inputSearch}
          />
          <div className="grid gap-6 grid-cols-4 mt-6 max-h-[80%] h-full">
            {activateSearch ? null : (
              <div className="col-span-1">
                <CategoriesBar />
              </div>
            )}
            <div
              className={classNames(
                "h-full",
                activateSearch ? "col-span-4" : "col-span-3"
              )}
            >
              {error ? (
                <Alert severity="error">No se encontraron los recursos</Alert>
              ) : loading ? (
                <div className='flex items-center w-full justify-center min-h-[350px]'>
                  <Spinner />
                </div>
              ) : (
                <div className="grid grid-cols-3 gap-4 overflow-auto overflow-x-hidden max-h-[600px]">
                  {products.map((product) => (
                    <CustomBox
                      key={product.idResourcesType}
                      product={product}
                      onClick={(product) => handleSelectedProduct(product)}
                    />
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </Card>

      <div className="mt-6">
        <Budget />
      </div>
    </div>
  );
};

export const CustomTabMessage = ({ text }) => {
  return (
    <div className="bg-brand-300 w-full py-2 px-4 mb-4 rounded-md">
      <p className="text-white font-semibold">{text}</p>
    </div>
  );
};

export default CalculatorScreen;