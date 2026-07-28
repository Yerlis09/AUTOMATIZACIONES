export type RoutesType = {
  name: string;
  layout?: string;
  component: JSX.Element;
  icon: JSX.Element | string;
  path: string;
  secondary?: boolean;
  id: number;
  role: string[];
};
