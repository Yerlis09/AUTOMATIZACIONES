import { Tooltip } from "@mui/material";

/* Icons */
import DeleteIcon from "@mui/icons-material/Delete";
import CreateIcon from "@mui/icons-material/Create";
import VisibilityIcon from "@mui/icons-material/Visibility";
import PictureAsPdfIcon from "@mui/icons-material/PictureAsPdf";
import DownloadIcon from "@mui/icons-material/Download";
import AssignmentLateOutlinedIcon from "@mui/icons-material/AssignmentLateOutlined";
import SendIcon from "@mui/icons-material/Send";
import CloseIcon from "@mui/icons-material/Close";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";

type Props = {
  icon:
    | "delete"
    | "update"
    | "see"
    | "pdf"
    | "download"
    | "annotations"
    | "send"
    | "close"
    | "run";
  tooltipText: string;
  action: () => void;
};

const TooltipIconButton = (props: Props) => {
  const { icon, tooltipText, action } = props;

  const getSelectedIcon = () => {
    switch (icon) {
      case "delete":
        return <DeleteIcon />;
      case "update":
        return <CreateIcon />;
      case "see":
        return <VisibilityIcon />;
      case "pdf":
        return <PictureAsPdfIcon />;
      case "download":
        return <DownloadIcon />;
      case "annotations":
        return <AssignmentLateOutlinedIcon />;
      case "send":
        return <SendIcon />;
      case "close":
        return <CloseIcon />;
      case "run":
        return <PlayArrowIcon />;
      default:
        return null;
    }
  };

  return (
    <button className="text-gray-400 hover:text-brand-300" onClick={action}>
      <Tooltip title={tooltipText} placement="top" arrow>
        {getSelectedIcon()}
      </Tooltip>
    </button>
  );
};

export default TooltipIconButton;
