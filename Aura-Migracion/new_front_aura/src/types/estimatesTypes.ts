export type State = {
  activeTab: number;
  // selectedCategory: number;
  selectedEstimate: string | null;
  estimates: Estimate[];
  mainFormData: MainFormData;
  projectsData: string[];
  selectedProject: string | null;
  estimatesByProject: Estimate[];
  selectedEstimateData: Estimate;
  updatingStatus: boolean;
  updatingEstimateId: string | null;
  // addCategory?: (id: number) => void;
  addProduct?: (product: Product, hasEstimateId: boolean) => void;
  setActiveTab?: (activeTab: number) => void;
  removeProduct?: (id: string) => void;
  addEstimate?: () => void;
  removeEstimate?: (id: string) => void;
  setSelectedEstimate?: (id: string) => void;
  setNewEstimatePropertyValue?: (id: string, key: string, newName: string | number) => void;
  modifyProductData?: (
    estimateId: string,
    productId: string,
    key: string,
    newValue: string | number | string[],
  ) => void;
  modifyMainFormData?: (key: string, newValue: string | number) => void;
  setProjectsData?: (projectByTeam: string[]) => void;
  setEstimateByProject?: (project: Estimate[]) => void;
  setEstimateByProjectStatus?: (status: boolean) => void;
  setSelectedEstimateData?: (estimate: Estimate) => void;
  updateExistingEstimate?: (estimate: Estimate) => void;
  setUpdatingStatus?: (status: boolean) => void;
  modifyMainFormDataByProject?: (userName: string, email: string) => void;
  resetOnPropertyChange?: (estimateId: string, productId: string, parameter: string) => void;
  resetState?: () => void;
  modifyTransversalCosts?: (estimateId: string, estimate: Estimate) => void;
  modifyProductEnterpriseData?: (estimateId: string, productId: string, newValue: string, operation: number) => void;
  modifyResAndConsValues?: (estimateId: string, productId: string, infraCost: number, total: number) => void;
  setFirstProductWhenRemove?: (position: number) => void;
  setNewEstimateByProjectFileValue?: (id: string, newValue: string) => void;
  modifyMainFormDataCellTrain?: (cell: number, train: number) => void;
};

type MainFormData = {
  teamId: number | null;
  cellId: number | null;
  projectName: string;
  userName: string;
  email: string;
  linkGLPI: string;
};

// TODO: BORRAR
export type Product = {
  id: string;
  azureRol?: string;
  resourcesGroup?: string;
  operationCost?: string;
  enterpriseName?: string;
  infraCost?: string;
  environment?: string;
  azureName?: string;
  region: string;
  name: string;
  type: string;
  billingType: string;
  savingsPlanType?: string | null;
  reservedInstanceType: string;
  total: any;
  reservationPaymentOptions: string | null;
  idResourcesType: number;
  idResourceType?: number;
  idCategory: number;
  resourcesTypeName: string;
  site: string;
  regionData?: string[];
  namesData?: string[];
  typeData?: string[];
  billingTypeData?: string[];
  productFullData?: any[];
  reservationTerm?: string;
  quantity?: number;
};

export type Resource = {
  id: string;
  azureRol?: string;
  resourcesGroup?: string;
  operationCost?: number;
  enterpriseName?: string;
  infraCost?: number;
  environment?: string;
  azureName?: string;
  region: string;
  name: string;
  type: string;
  billingType: string;
  savingsPlanType?: string | null;
  reservedInstanceType: string;
  total: any;
  reservationPaymentOptions: string | null;
  idResourcesType: number;
  idResourceType?: number;
  idCategory: number;
  resourcesTypeName: string;
  site: string;
  regionData?: string[];
  namesData?: string[];
  typeData?: string[];
  billingTypeData?: string[];
  productFullData?: any[];
  reservationTerm?: string;
  quantity?: number;
  statusDeployment?: string;
  releaseId?: number;
  environmentId?: number;
  skuTerraform?: string;
  storageData?: any;
  storagePrice?: number;
  resourceK8sType?: string;
  namespaceK8sName?: string;
  accessGateway?: string;
  dnsNameGateway?: string;
  pathGateway?: string;
};

type EnvironmentTotals = {
  capexTotal?: number;
  opexTotal?: number;
  operationTotal?: number;
  annualTotal?: number;
  transversalCost?: number;
};

export type File = {
  name: string;
  lastModified: number;
  webkitRelativePath: string;
  size: number;
  type: string;
};

export type Estimate = {
  id?: string;
  name: string;
  teamId: number | null;
  cellId: number | null;
  remarks: string | null;
  projectName: string;
  userName: string;
  email: string;
  costDev: EnvironmentTotals;
  costProd: EnvironmentTotals;
  costTest: EnvironmentTotals;
  products: Resource[];
  supremeTotal: number;
  idStatusEstimate?: string;
  idStatusEstimatesPo?: string;
  idStatusEstimatesCloud?: string;
  userCreate?: string;
  teamName?: string;
  file?: File | null | Blob | any;
  linkGLPI?: string;
};

export type Notification = {
  total: number;
  estimates: Estimate[];
};

export const STATUS = {
  sentUser: "DYT Enviada al usuario",
  budgetPending: "DYT Pendiente de presupuesto",
  sentCloud: "DYT Enviada a Cloud con presupuesto",
  deployPending: "DYT Pendiente por despliegue",
  returned: "DYT Devuelta Arquitectura",
  completed: "DYT Completada",
  rejected: "DYT Rechazada",
};

export const STATUS_CLOUD = [
  { id: 2, name: "DYT Completada" },
  { id: 3, name: "DYT Rechazada" },
  { id: 4, name: "DYT Pendiente por despliegue" },
  { id: 5, name: "DYT Devuelta Arquitectura" },
];
