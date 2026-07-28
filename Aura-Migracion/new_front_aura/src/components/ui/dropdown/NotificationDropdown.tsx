import DraftsOutlinedIcon from "@mui/icons-material/DraftsOutlined";
import EmailOutlinedIcon from "@mui/icons-material/EmailOutlined";

/* Components */
import { NotificationIcon } from "../icons/NotificationIcon";
import Dropdown from "./Dropdown";

/* Hooks */
import useRole from "../../../hooks/useRole";

/* Store */
import { useResourcesStore } from "../../../stores";

export const NotificationDropdown = () => {
  const { role } = useRole();
  const notification = useResourcesStore((state) => state.notification);

  return (
    <Dropdown
      button={
        <span className="cursor-pointer text-gray-600 hover:text-brand-300 transition">
          <NotificationIcon />
        </span>
      }
      animation="origin-[65%_0%] md:origin-top-right transition-all duration-300 ease-in-out"
      children={
        <div className="flex w-[360px] flex-col gap-3 rounded-[20px] bg-white shadow-xl shadow-shadow-500 sm:w-[460px]">
          <div className="flex items-center justify-between p-4">
            <p className="text-base text-gray-500 font-bold text-navy-700">
              Notificaciones
            </p>
            <div className="flex justify-center items-center bg-brand-300 w-6 h-6 rounded-full">
              <p className="text-white font-bold text-xs">
                {notification.total}
              </p>
            </div>
          </div>
          {notification?.estimates?.length > 0 ? (
            <div className='max-h-[400px] overflow-auto px-2 pb-3'>
              {notification?.estimates?.map((notification) => (
                <button
                  key={notification?.id}
                  className="group flex w-full items-center px-3 py-2 rounded-xl hover:bg-gray-100"
                >
                  <div className="flex bg-gray-600 group-hover:bg-brand-300 text-white h-full w-[65px] items-center justify-center rounded-xl p-3 text-5xl">
                    <EmailOutlinedIcon />
                  </div>
                  <div className="ml-2 flex h-full w-full flex-col justify-center rounded-lg px-1 text-sm">
                    <p className="text-left group-hover:text-brand-300 text-base font-bold text-gray-500">
                      Estimado con ID {notification.id}
                    </p>
                    <p className="font-base text-left text-xs text-gray-900">
                      El estimado con nombre{" "}
                      <span className="font-bold">{notification.name}</span>{" "}
                      pendiente de{" "}
                      {role === "" ? "despliegue" : "presupuesto"}.
                    </p>
                  </div>
                </button>
              ))}
            </div>
          ) : (
            <button className="group flex w-full items-center px-3 py-2 rounded-xl hover:bg-gray-100">
              <div className="flex bg-gray-600 group-hover:bg-brand-300 text-white h-full w-[65px] items-center justify-center rounded-xl p-3 text-5xl">
                <DraftsOutlinedIcon />
              </div>
              <div className="ml-2 flex h-full w-full flex-col justify-center rounded-lg px-1 text-sm">
                <p className="text-left group-hover:text-brand-300 text-base font-bold text-gray-500">
                  Notificaciones pendientes:
                </p>
                <p className="font-base text-left text-xs text-gray-500">
                  De momento no cuentas con notificaciones pendientes
                </p>
              </div>
            </button>
          )}
        </div>
      }
      classNames={"py-2 top-4 -left-[230px] md:-left-[440px] w-max"}
    />
  );
};
