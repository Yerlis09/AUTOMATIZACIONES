import { Resource } from '../../types/estimatesTypes';

type Props = {
  resources: Resource[]
}

export const ResourceToDeployQuantity = (props: Props) => {
  const { resources } = props;

  const getStatusForResources = () => {
    const resourcesNotDeployed = resources.filter(
      (resource) => resource?.statusDeployment !== "Deployed"
    );

    return resourcesNotDeployed.length
  }

  if (resources.length <= 0) return null;

  if (getStatusForResources() > 0) return (
    <div className='bg-gray-100 px-3 py-1 rounded-md'><p className='text-gray-500 font-bold text-sm'>{getStatusForResources()} / {resources.length} Pendientes</p></div>
  )

  return <div className='bg-green-100 px-3 py-1 rounded-md'><p className='text-green-600 font-bold text-sm'>Desplegado</p></div>;
}