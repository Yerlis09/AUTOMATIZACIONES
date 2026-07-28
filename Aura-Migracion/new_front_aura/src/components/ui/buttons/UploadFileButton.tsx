import { useRef, useState } from "react";
import { toast } from "react-toastify";
import { Tooltip } from "@mui/material";
import FileUploadRoundedIcon from "@mui/icons-material/FileUploadRounded";
import classNames from "classnames";

/* Types */
import { Estimate, STATUS } from "../../../types/estimatesTypes";
import { ROLES } from "../../../types/loginTypes";

/* Hooks */
import useRole from "../../../hooks/useRole";

type Props = {
  estimate: any;
  allEstimates: Estimate[];
  setEstimates: any;
};

export const UploadFileButton = (props: Props) => {
  const { estimate, allEstimates, setEstimates } = props;

  const [selectedFileEstimateId, setSelectedFileEstimateId] = useState(null);
  const fileRef: any = useRef();
  const { role } = useRole();

  const handleUploadFile = (id: string) => {
    setSelectedFileEstimateId(id);
    fileRef.current.click();
  };

  const handleFileChange = (event) => {
    const file = event.target.files[0];
    const updatedEstimates = allEstimates.map((estimate: Estimate) => {
      if (estimate.id === selectedFileEstimateId) {
        return { ...estimate, file };
      } else {
        return estimate;
      }
    });
    setEstimates(updatedEstimates);
    toast.success(
      `El archivo se cargo para el estimado con id: ${selectedFileEstimateId}`
    );
  };

  if (
    role !== ROLES.AuraUser ||
    estimate.idStatusEstimatesPo !== STATUS.budgetPending
  ) {
    return null;
  }

  return (
    <>
      <input
        type="file"
        onChange={handleFileChange}
        ref={fileRef}
        className="hidden"
      />
      <button
        className="text-gray-400"
        onClick={() => handleUploadFile(estimate.id)}
      >
        <Tooltip title="Subida de archivo" placement="top" arrow>
          <FileUploadRoundedIcon
            className={classNames(
              estimate?.file ? "text-brand-300" : "text-gray-400",
              "hover:text-brand-300"
            )}
          />
        </Tooltip>
      </button>
    </>
  );
};