import { useEffect, useState } from "react";
import CheckCircleOutlineIcon from "@mui/icons-material/CheckCircleOutline";
import HighlightOffOutlinedIcon from "@mui/icons-material/HighlightOffOutlined";

/* Components */
import CustomDialog from "./CustomDialog";

/* Store */
import { useCloudStore } from "../../../stores/cloud/cloud.store";
import {
  Box,
  Button,
  Card,
  Divider,
  LinearProgress,
  LinearProgressProps,
  Typography,
} from "@mui/material";
import classNames from 'classnames';

const dummyData = [
  {
    id: 1,
    name: "Azure App Service Basic Plan",
    region: "eastus",
    type: "App Services",
    progress: 100,
    status: "success",
  },
  {
    id: 2,
    name: "Azure App Service Basic Plan",
    region: "eastus",
    type: "App Services",
    progress: 100,
    status: "error",
  },
  {
    id: 3,
    name: "Azure App Service Basic Plan",
    region: "eastus",
    type: "App Services",
    progress: null,
    status: null,
  },
];

const EnvironmentDeployDialog = () => {
  const openModalDeploy = useCloudStore((state) => state.modalDeploy);
  const resetResources = useCloudStore((state) => state.reset);

  return (
    <CustomDialog
      maxWidth="sm"
      open={openModalDeploy}
      title="Flujo de despliegue Desarrollo"
      handleClose={resetResources}
    >
      {dummyData.map((test, index) => (
        <Box key={test.id}>
          <ResourceBox test={test} />
          {index !== dummyData.length - 1 && <Divider className='my-5' />}
        </Box>
      ))}
    </CustomDialog>
  );
};

const ResourceBox = ({ test }) => {
  const [progress, setProgress] = useState(10);

  useEffect(() => {
    if (test.progress) {
      setProgress(test.progress);
    } else {
      const timer = setInterval(() => {
        setProgress((prevProgress) =>
          prevProgress >= 100 ? 10 : prevProgress + 10
        );
      }, 800);
      return () => {
        clearInterval(timer);
      };
    }
  }, []);

  return (
    <div className="grid grid-cols-2 gap-6">
      <Card className="p-4">
        <p className="text-gray-500">
          <span className="font-bold">Nombre:</span> {test.name}
        </p>
        <p className="text-gray-500">
          <span className="font-bold">Tipo:</span> {test.type}
        </p>
        <p className="text-gray-500">
          <span className="font-bold">Región:</span> {test.region}
        </p>
      </Card>
      <Box sx={{ width: "100%", alignSelf: "center" }}>
        <LinearProgressWithLabel
          color={test.status ? test.status : "success"}
          className="h-3 rounded-full"
          variant="determinate"
          value={progress}
          status={test.status}
        />
      </Box>
    </div>
  );
};

function LinearProgressWithLabel(
  props: LinearProgressProps & { value: number, status: string }
) {
  const getStatusColorCheck = () => {
    if (!props.status) return 'text-gray-300'
    if (props.status === 'error') return 'text-gray-300'
    if (props.status === 'success') return 'text-[#28B463]'
  }
  const getStatusColorError = () => {
    if (!props.status) return 'text-gray-300'
    if (props.status === 'error') return 'text-[#E74C3C]'
    if (props.status === 'success') return 'text-gray-300'
  }
  return (
    <div className="flex flex-col">
      <Box sx={{ display: "flex", alignItems: "center" }}>
        <Box sx={{ width: "100%", mr: 1 }}>
          <LinearProgress variant="determinate" {...props} />
        </Box>
        <Box sx={{ minWidth: 35 }}>
          <Typography variant="body2" color="text.secondary">{`${Math.round(
            props.value
          )}%`}</Typography>
        </Box>
      </Box>
      <div className="flex items-center justify-between py-2">
        <p className="font-bold text-gray-500">Status:</p>
        <CheckCircleOutlineIcon  className={classNames(getStatusColorCheck())}/> 
        <HighlightOffOutlinedIcon className={classNames(getStatusColorError())}/>
        <Button variant="outlined" size="small">
          Info
        </Button>
      </div>
    </div>
  );
}

export default EnvironmentDeployDialog;
