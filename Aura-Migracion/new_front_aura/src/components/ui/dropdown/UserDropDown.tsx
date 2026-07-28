import { useNavigate } from "react-router-dom";
import { Avatar } from "@mui/material";
import MailOutlineIcon from "@mui/icons-material/MailOutline";
import LogoutIcon from "@mui/icons-material/Logout";

/* Hooks */
import useRole from "../../../hooks/useRole";

/* Components */
import Dropdown from "./Dropdown";

/* Store */
import { useAuthStore } from "../../../stores";

/* Types */
import { ROLES } from "../../../types/loginTypes";

export const UserDropDown = () => {
  const navigate = useNavigate();
  const { email, role } = useRole();
  const logout = useAuthStore((state) => state.logout);

  const handleLogOut = () => {
    logout();
    navigate("/login");
  };

  const getRoleLabel = () => {
    switch (role) {
      case ROLES.AuraAdmin:
        return "Aura Admin";
      case ROLES.AuraQA:
        return "Aura QA";
      case ROLES.AuraTec:
        return "Aura Tec";
      case ROLES.AuraUser:
        return "Aura User";
      case ROLES.Aura_Aliados_B2B:
        return "Aura Aliados B2B";
      case ROLES.Aura_Aliados_B2C:
        return "Aura Aliados B2C";
      default:
        return "";
    }
  };

  return (
    <Dropdown
      button={
        <Avatar
          className="cursor-pointer hover:bg-brand-300"
          sx={{ width: 32, height: 32 }}
        >
          {email[0]}
        </Avatar>
      }
      children={
        <div className="flex px-4 py-2 flex-col justify-start rounded-[20px] bg-white bg-cover bg-no-repeat shadow-xl shadow-shadow-500">
          <div className="flex items-center gap-2">
            <MailOutlineIcon className="text-gray-600" />
            <p className="text-sm font-light text-navy-700">
              {email}
            </p>
          </div>
          <div className="mt-3 h-px w-full bg-gray-200" />

          <div className="py-2 flex flex-col">
            <div className="bg-brand-300 rounded-md mb-2 py-2 flex items-center justify-center">
              <p className="text-white font-bold">{getRoleLabel()}</p>
            </div>
            <button
              onClick={handleLogOut}
              className="text-left text-sm font-medium rounded-md py-2 text-red-500 hover:font-bold hover:bg-gray-50"
            >
              <LogoutIcon />
              <span className="ml-3">Log Out</span>
            </button>
          </div>
        </div>
      }
      classNames={"py-2 top-8 -left-[180px] w-max"}
    />
  );
};
