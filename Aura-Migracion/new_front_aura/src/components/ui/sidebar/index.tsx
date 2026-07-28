import useRole from '../../../hooks/useRole';
import { routes } from '../../../routes/routes';
//import { ROLES } from '../../../types/loginTypes';

import { SidebarLinks } from './Links';

export const Sidebar = () => {
  const { role } = useRole();

  const getSidebarLinksByRole = () => {
    return routes.filter(route =>
      Array.isArray(route.role) &&
      (route.role.includes(role) || route.role.includes('all'))
    );
  };

  
  return (
    <div
      className='w-[80px] lg:w-[290px] duration-175 linear fixed !z-50 flex min-h-full flex-col bg-white pb-10 shadow-2xl shadow-white/5 transition-all md:!z-50 lg:!z-50 xl:!z-0'
    >
      <div className={`mx-[56px] mt-[50px] hidden lg:flex items-center`}>
        <div className="mt-1 ml-1 h-2.5 font-poppins text-[19px] font-bold uppercase text-navy-700">
          Dashboard <span className="font-medium">AURA</span> 
        </div>
      </div>
      <div className="lg:mt-[58px] mb-7 lg:h-px bg-gray-300" />

      <ul className="mb-auto pt-1">
        <SidebarLinks routes={getSidebarLinksByRole()} />
      </ul>
    </div>
  );
};