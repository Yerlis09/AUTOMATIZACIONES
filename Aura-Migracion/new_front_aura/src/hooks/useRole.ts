import { Role, User } from "../types/loginTypes";
import jwt_decode from "jwt-decode";

const useRole = (): Role => {
  const token = localStorage.getItem("auth_token");
  const email = localStorage.getItem("email");
  const role = localStorage.getItem("role");
  const user = localStorage.getItem("user");

  if (token) {
    //const userDecoded = jwt_decode<User>(token);

    return {
      create: false,
      update: false,
      delete: false,
      view: true,
      role,
      email,
      user,
    };
  }

  return {
    create: false,
    update: false,
    delete: false,
    view: false,
    role: null,
    email: null,
    user: null,
  };
};

export default useRole;
