import { useNavigate } from "react-router-dom";

/* Components */
import TooltipIconButton from './TooltipIconButton';

/* Hooks */
import useRole from '../../../hooks/useRole';

/* Types */
import { ROLES } from '../../../types/loginTypes';

/* Store */
import { useResourcesStore } from '../../../stores';

export const UpdateButton = ({ estimate }) => {
  const { role } = useRole();
  const setUpdatingStatus = useResourcesStore((state) => state.setUpdatingStatus);
  const setUpdatingEstimate = useResourcesStore((state) => state.setUpdatingEstimate);
  const navigate = useNavigate();

  const handleUpdateEstimate = () => {
    setUpdatingStatus(true)
    setUpdatingEstimate(estimate)

    const queryParams = new URLSearchParams({
      id: estimate.id,
      update: 'true'
    });
    const url = `/dashboard/resources?${queryParams.toString()}`;
    navigate(url);
  };

  if (role !== ROLES.AuraUser) return null;

  return (
    <>
      <TooltipIconButton
        icon="update"
        tooltipText="Actualizar Estimado"
        action={handleUpdateEstimate}
      />
    </>
  );
};
