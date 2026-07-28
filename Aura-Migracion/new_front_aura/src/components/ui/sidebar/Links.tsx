import { Link, useLocation } from "react-router-dom";

import { RoutesType } from "../../../types/routeTypes";
import DashIcon from "../icons/DashIcon";

export const SidebarLinks = (props: { routes: RoutesType[] }): JSX.Element => {
  const location = useLocation();

  const { routes } = props;

  const activeRoute = (routeName: string) => {
    return location.pathname.includes(routeName);
  };

  const createLinks = (routes: RoutesType[]) => {
    return routes.map((route, index) => {
      return (
        <Link key={index} to={route.layout + "/" + route.path}>
          <div className="relative mb-3 flex hover:cursor-pointer">
            <li
              className="my-[3px] flex cursor-pointer items-center px-6 lg:px-8"
              key={index}
            >
              <span
                className={`${
                  activeRoute(route.path)
                    ? "font-bold text-brand-300"
                    : "font-medium text-gray-600"
                }`}
              >
                {route.icon ? route.icon : <DashIcon />}
              </span>
              <p
                className={`leading-1 ml-4 hidden lg:flex ${
                  activeRoute(route.path)
                    ? "font-bold text-navy-700"
                    : "font-medium text-gray-600"
                }`}
              >
                {route.name}
              </p>
            </li>
            {activeRoute(route.path) ? (
              <div className="absolute right-0 top-px h-9 w-1 rounded-lg bg-brand-300" />
            ) : null}
          </div>
        </Link>
      );
    });
  };

  return <>{createLinks(routes)}</>;
};
