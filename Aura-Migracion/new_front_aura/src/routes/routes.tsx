//import CalculateIcon from '@mui/icons-material/Calculate';
//import TaskIcon from '@mui/icons-material/Task';
import SettingsIcon from '@mui/icons-material/Settings';

import { Analisis } from '../pages/home/analysis/Analisis';
import { Cobertura } from '../pages/home/coverage/Cobertura';

export const routes = [
  {
    id: 1,
    name: "Análisis CAB",
    layout: "/dashboard",
    path: "analisis",
    icon: <SettingsIcon className="h-6 w-6" />,
    component: <Analisis />,
    secondary: true,
    role: ['all'],
    fullUrl: '/dashboard/analisis'
  },  
  {
    id: 2,
    name: "Consulta cobertura",
    layout: "/dashboard",
    path: "cobertura",
    icon: <SettingsIcon className="h-6 w-6" />,
    component: <Cobertura />,
    secondary: true,
    role: ['all'],
    fullUrl: '/dashboard/cobertura'
  }
];