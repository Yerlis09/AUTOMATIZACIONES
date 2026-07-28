import InfoIcon from "@mui/icons-material/Info";
import { Tooltip } from "@mui/material";

type Props = {
    title: string;
    placement: "top" | "bottom" | "left" | "right" | "bottom-end" | "bottom-start" | "left-end" | "left-start" | "right-end" | "right-start" | "top-end" | "top-start";
}

const TooltipCustom = (props: Props) => {
    const {title, placement} = props;
  return (
    <Tooltip title={title} placement={placement}>
        <InfoIcon className="text-gray-400" />
      </Tooltip>
  )
}

export default TooltipCustom;