import { Navigate } from "react-router-dom";
import jwtDecode from "jwt-decode";

type Props = {
  children?: React.ReactNode;
};

const ProtectedRoute = ({ children }: Props) => {
  const authToken = localStorage.getItem("auth_token");

  if (!authToken) {
    return <Navigate to="/login" replace />;
  }

  try {
    const decoded: any = jwtDecode(authToken);

    // Si quieres, puedes validar fecha de expiración
    if (decoded.exp && decoded.exp * 1000 < Date.now()) {
      console.warn("Token expirado");
      localStorage.removeItem("auth_token");
      return <Navigate to="/login" replace />;
    }
  } catch (err) {
    console.error("Token inválido:", authToken, err);
    localStorage.removeItem("auth_token");
    return <Navigate to="/login" replace />;
  }

  return children;
};

export default ProtectedRoute;
