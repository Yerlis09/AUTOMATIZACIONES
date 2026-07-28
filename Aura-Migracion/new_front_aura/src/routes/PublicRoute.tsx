import { Navigate } from "react-router-dom";

type Props = {
  children?: React.ReactNode;
  redirectPath?: string;
};

const PublicRoute = ({ children, redirectPath = "/" }: Props) => {
  const authToken = localStorage.getItem("auth_token");

  if (authToken) {
    return <Navigate to={redirectPath} replace />;
  }

  return children;
};

export default PublicRoute;
