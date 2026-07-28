import { create } from "zustand";
import { Product } from "../../types/estimatesTypes";
import { immer } from "zustand/middleware/immer";

interface State {
  developmentResources: Product[];
  productionResources: Product[];
  modalResources: boolean;
  modalDeploy: boolean;
}

interface Actions {
  setResourcesByCategory: (resources: Product[]) => void;
  openDeployDialog: () => void;
  reset: () => void;
}

const initialState: State = {
  modalResources: false,
  modalDeploy: false,
  developmentResources: [],
  productionResources: [],
};

export const useCloudStore = create<State & Actions>()(
  immer((set) => ({
    ...initialState,

    setResourcesByCategory: (resources: Product[]) => {
      const resourcesByEstimate = structuredClone(resources);
      const development = resourcesByEstimate.filter((resource) => resource.environment === "Desarrollo");
      const production = resourcesByEstimate.filter((resource) => resource.environment === "Producción");

      set({ developmentResources: development, productionResources: production, modalResources: true });
    },
    openDeployDialog: () => {
      set({ modalDeploy: true });
    },
    reset: () => set(initialState),
  })),
);
