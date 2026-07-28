import { create, StateCreator } from "zustand";
import { devtools } from "zustand/middleware";
import { immer } from "zustand/middleware/immer";
import { v4 as uuidv4 } from "uuid";

/* Types */
import { Estimate, Notification, Resource } from "../../types/estimatesTypes";

/* Utils */
import { initialEstimate } from "../../utils/initialEstimate";

interface State {
  selectedCategory: number;
  estimates: Estimate[];
  activeEstimate: string | null;
  notification: Notification;
  updatingStatus: boolean;
}

interface Actions {
  updateSelectedCategory: (value: number) => void;
  updateEstimateName: (value: string) => void;
  addEstimate: () => void;
  setInitialActiveEstimate: () => void;
  updateActiveEstimate: (id: string) => void;
  setUpdatingStatus: (status: boolean) => void;
  setUpdatingEstimate: (updatingEstimate: Estimate) => void;
  updateEstimateTotals: (estimateId: string, dev: any, prod: any, supremeTotal: number) => void;
  deleteEstimate: (id: string) => void;
  addProductToEstimate: (resourceToAdd: Resource) => void;
  updateProductData: (resourceId: string, key: string, newValue: string | number | string[]) => void;
  updateProductInfraAndTotal: (resourceId: string, infraCost: number, total: number) => void;
  updateProductEnterpriseData: (
    resourceId: string,
    enterpriseName: string,
    operationalCost: number,
    skuTerraform: string,
  ) => void;
  resetProductDataOnChange: (resourceId: string, key: string) => void;
  removeProduct: (resourceId: string) => void;
  updateNotifications: (notification: Notification) => void;
  reset: () => void;
}

const initialState: State = {
  selectedCategory: 1,
  estimates: [initialEstimate()],
  activeEstimate: null,
  notification: {
    total: 0,
    estimates: [],
  },
  updatingStatus: false,
};

const storeResourceApi: StateCreator<State & Actions, [["zustand/immer", never]]> = (set, get) => ({
  ...initialState,

  updateSelectedCategory: (value: number) => set({ selectedCategory: value }),
  addEstimate: () => {
    const estimates = get().estimates;
    set((state) => {
      state.estimates = [...estimates, initialEstimate()];
    });
  },
  setInitialActiveEstimate: () => {
    const firstEstimate = get().estimates[0];
    set({ activeEstimate: firstEstimate.id });
  },
  setUpdatingStatus: (status: boolean) => {
    set({ updatingStatus: status });
  },
  setUpdatingEstimate: (updatingEstimate: Estimate) => {
    set((state) => {
      state.estimates = [updatingEstimate];
    });
  },
  updateActiveEstimate: (id: string) => set({ activeEstimate: id }),
  deleteEstimate: (id: string) => {
    const newId = uuidv4();
    const estimates = get().estimates;
    const index = estimates.findIndex((estimate) => estimate.id === id);
    if (index !== -1) {
      if (estimates.length > 1) {
        if (index >= 1) {
          set((state) => {
            state.activeEstimate = state.estimates[index - 1].id;
            state.estimates.splice(index, 1);
          });
        }
        if (index === 0) {
          set((state) => {
            state.activeEstimate = state.estimates[index + 1].id;
            state.estimates.splice(index, 1);
          });
        }
      } else {
        set((state) => {
          state.estimates[index].products = [];
          state.estimates[index].name = "";
          state.estimates[index].id = newId;
          state.activeEstimate = newId;
        });
      }
    }
  },
  updateEstimateName: (value: string) => {
    const estimates = get().estimates;
    const activeEstimate = get().activeEstimate;

    if (estimates) {
      const index = estimates.findIndex((estimate) => estimate.id === activeEstimate);

      if (index !== -1) {
        set((state) => {
          state.estimates[index].name = value;
        });
      }
    }
  },
  updateEstimateTotals: (estimateId: string, dev: any, prod: any, supremeTotal: number) => {
    if (!estimateId) return;
    const estimates = get().estimates;
    const index = estimates.findIndex((estimate) => estimate.id === estimateId);

    if (index !== -1) {
      set((state) => {
        state.estimates[index].costDev = dev;
        state.estimates[index].costProd = prod;
        state.estimates[index].supremeTotal = supremeTotal;
      });
    }
  },
  addProductToEstimate: (resourceToAdd: Resource) => {
    const estimates = get().estimates;
    const activeEstimate = get().activeEstimate;

    if (estimates) {
      const index = estimates.findIndex((estimate) => estimate.id === activeEstimate);

      if (index !== -1) {
        set((state) => {
          state.estimates[index].products.push(resourceToAdd);
        });
      }
    }
  },
  updateProductData: (resourceId: string, key: string, newValue: string | number | string[]) => {
    set((state) => {
      if (!state.activeEstimate) return;

      const estimate = state.estimates?.find((e) => e.id === state.activeEstimate);

      if (estimate) {
        const resource = estimate.products?.find((p) => p.id === resourceId);
        if (resource) {
          resource[key] = newValue;
        }
      }
    });
  },
  removeProduct: (resourceId: string) => {
    const estimates = get().estimates;
    const activeEstimate = get().activeEstimate;
    const estimateData = estimates?.find((e) => e.id === activeEstimate);
    const index = estimates.findIndex((estimate) => estimate.id === activeEstimate);

    if (estimateData) {
      if (index !== -1) {
        const products = estimateData.products.filter((product) => product.id !== resourceId);
        set((state) => {
          state.estimates[index].products = products;
        });
      }
    }
  },
  updateProductEnterpriseData: (
    resourceId: string,
    enterpriseName: string,
    operationalCost: number,
    skuTerraform: string,
  ) => {
    set((state) => {
      if (!state.activeEstimate) return;

      const estimate = state.estimates?.find((e) => e.id === state.activeEstimate);

      if (estimate) {
        const resource = estimate.products?.find((p) => p.id === resourceId);
        if (resource) {
          resource.enterpriseName = enterpriseName;
          resource.operationCost = operationalCost;
          resource.skuTerraform = skuTerraform;
        }
      }
    });
  },
  updateProductInfraAndTotal: (resourceId: string, infraCost: number, total: number) => {
    set((state) => {
      if (!state.activeEstimate) return;

      const estimate = state.estimates?.find((e) => e.id === state.activeEstimate);

      if (estimate) {
        const resource = estimate.products?.find((p) => p.id === resourceId);
        if (resource) {
          resource.infraCost = infraCost;
          resource.total = total;
        }
      }
    });
  },
  resetProductDataOnChange: (resourceId: string, key: string) => {
    set((state) => {
      if (!state.activeEstimate) return;

      const estimate = state.estimates?.find((e) => e.id === state.activeEstimate);

      if (estimate) {
        const resource = estimate.products?.find((p) => p.id === resourceId);
        if (resource) {
          switch (key) {
            case "region":
              resource.namesData = [];
              resource.typeData = [];
              resource.billingTypeData = [];
              resource.name = "";
              resource.type = "";
              resource.billingType = "";
              resource.total = 0;
              resource.operationCost = 0;
              resource.enterpriseName = "";
              return;
            case "name":
              resource.typeData = [];
              resource.billingTypeData = [];
              resource.type = "";
              resource.billingType = "";
              resource.total = 0;
              resource.operationCost = 0;
              resource.enterpriseName = "";
              return;
            case "type":
              resource.billingTypeData = [];
              resource.billingType = "";
              resource.total = 0;
              resource.operationCost = 0;
              resource.enterpriseName = "";
              return;
            case "billing":
              resource.total = 0;
              resource.operationCost = 0;
              resource.enterpriseName = "";
              return;
            default:
              return;
          }
        }
      }
    });
  },
  updateNotifications: (notification: Notification) => {
    set((state) => {
      state.notification = notification;
    });
  },
  reset: () => set(initialState),
});

export const useResourcesStore = create<State & Actions>()(devtools(immer(storeResourceApi)));
