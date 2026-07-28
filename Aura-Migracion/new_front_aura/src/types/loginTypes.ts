export type CaptchaResponse = {
  error: number;
  message: string;
  values: CaptchaValues;
};

export type CaptchaValues = {
  space: string;
  Image: string;
};

type Operations = {
  id: number;
  role: string;
  createEstimate: boolean;
  updateEstimate: boolean;
  deleteEstimate: boolean;
  viewEstimate: boolean;
};

export type User = {
  sub: string;
  operations: Operations;
  iss: string;
  exp: number;
  iat: number;
  email: string;
  sessionTimer: number;
};

export type Captcha = {
  data: CaptchaValues;
  loading: boolean;
};

export type Role = {
  create: boolean;
  update: boolean;
  delete: boolean;
  view: boolean;
  role: RoleValue | null;
  email: string | null;
  user: string | null;
};

export const ROLES = {
  AuraAdmin: "AuraAdmin",
  AuraQA: "AuraQA",
  AuraTec: "AuraTec",
  AuraUser: "AuraUser",
  Aura_Aliados_B2B: "Aura_Aliados_B2B",
  Aura_Aliados_B2C: "Aura_Aliados_B2C",
};

export type RoleValue = (typeof ROLES)[keyof typeof ROLES];
