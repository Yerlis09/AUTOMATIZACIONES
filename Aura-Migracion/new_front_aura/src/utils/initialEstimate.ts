import { v4 as uuidv4 } from "uuid";

export const initialEstimate = () => {
  return {
    id: uuidv4(),
    name: "",
    teamId: null,
    cellId: null,
    remarks: null,
    projectName: "",
    userName: "",
    email: "",
    supremeTotal: 0,
    costDev: {
      capexTotal: 0,
      opexTotal: 0,
      operationTotal: 0,
      annualTotal: 0,
      transversalCost: 0,
    },
    costProd: {
      capexTotal: 0,
      opexTotal: 0,
      operationTotal: 0,
      annualTotal: 0,
      transversalCost: 0,
    },
    costTest: {
      capexTotal: 0,
      opexTotal: 0,
      operationTotal: 0,
      annualTotal: 0,
      transversalCost: 0,
    },
    products: [],
    file: null,
  };
};
