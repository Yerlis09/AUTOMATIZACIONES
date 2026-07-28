import { Resource } from "../types/estimatesTypes";
import { v4 as uuidv4 } from "uuid";

export const handleResourceToAdd = (resource: Resource) => {
  return {
    ...resource,
    idResourceType: resource.idResourcesType,
    operationCost: 0,
    infraCost: 0,
    enterpriseName: "",
    environment: "",
    id: `Temp-${uuidv4()}`,
    azureRol: "",
    resourcesGroup: "",
    azureName: "",
    region: "",
    name: "",
    type: "",
    billingType: "",
    savingsPlanType: null,
    reservedInstanceType: null,
    total: 0,
    reservationPaymentOptions: null,
    meterId: "",
    reservationTerm: "",
    quantity: 0,
    resourceK8sType: "",
    namespaceK8sName: "",
    secretK8sName: "",
    accessGateway: "",
    dnsNameGateway: "",
    pathGateway: "",
  };
};
