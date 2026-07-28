import React, {useEffect} from "react";
import { Routes, Route, Navigate, useLocation } from "react-router-dom";

/* Routes */
import { routes } from "../../routes/routes";

/* Components */
import { Sidebar } from "../../components/ui/sidebar";
import Navbar from "../../components/ui/navbar/Navbar";

/* Hooks */
import useRole from "../../hooks/useRole";
import { RoutesType } from "../../types/routeTypes";
import { ROLES } from "../../types/loginTypes";

export function DashboardLayout(props: { [x: string]: any }) {
  const { ...rest } = props;
  const location = useLocation();
  const { role } = useRole();
  const [currentRoute, setCurrentRoute] = React.useState("Main Dashboard");
  
  useEffect(() => {
    getActiveRoute(routes);    
  }, [location.pathname]);

  const getActiveRoute = (routes: RoutesType[]): string | boolean => {
    const currentUrl = window.location.href;

    const activeRoute = routes.find((route) =>
      currentUrl.includes(`${route.layout}/${route.path}`)
    );

    if (activeRoute) {
      setCurrentRoute(activeRoute.name);
      return activeRoute.name;
    }

    return false;
  };

  const getActiveNavbar = (routes: RoutesType[]): string | boolean => {
    const activeNavbar = false;
    for (let i = 0; i < routes.length; i++) {
      if (
        window.location.href.indexOf(routes[i].layout + routes[i].path) !== -1
      ) {
        return routes[i].secondary;
      }
    }
    return activeNavbar;
  };

  const getRoutesByRole = () => {
    switch (role) {
      case ROLES.AuraAdmin: {
        return routes.filter((route) => route.role );
      }
      case ROLES.AuraTec: {
        return routes.filter((route) => route.role );
      }
      case ROLES.AuraQA: {
       return routes.filter((route) => route.role );
      }
      case ROLES.AuraUser: {
        return routes.filter((route) => route.role );
      }
      case ROLES.Aura_Aliados_B2B: {
        return routes.filter((route) => route.role );
      }
      case ROLES.Aura_Aliados_B2C: {
        return routes.filter((route) => route.role );
      }
      default:
        return [];
    }
  }

  const getRoutes = (): any => {
    return getRoutesByRole().map(route => {
      if (route.layout === "/dashboard") {
        return (
          <Route
            path={`/${route.path}`}
            element={route.component}
            key={route.id}
          />
        );
      } else {
        return null;
      }
    })
  };

  return (
    <div className="flex h-full w-full">
      <Sidebar />
      <div className="h-full w-full bg-lightPrimary">
        <main
          className={`mx-[12px] h-full flex-none transition-all md:pr-2 ml-[120px] lg:ml-[330px]`}
        >
          <div className="h-full">
            <Navbar
              brandText={currentRoute}
              secondary={getActiveNavbar(routes)}
              {...rest}
            />
            <div className="pt-5s mx-auto mb-auto h-full min-h-[84vh] p-2 md:pr-2">
              <Routes>
                {getRoutes()}

                {role === ROLES.AuraUser ? (
                  <Route
                    path="/"
                    element={<Navigate to="/dashboard/resources" replace />}
                  />
                ) : null}
                {role === ROLES.AuraTec ? (
                  <Route
                    path="/"
                    element={<Navigate to="/dashboard/estimates" replace />}
                  />
                ) : null}
              </Routes>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
