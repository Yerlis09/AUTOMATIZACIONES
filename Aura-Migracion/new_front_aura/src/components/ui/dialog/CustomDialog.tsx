import Dialog from "@mui/material/Dialog";
import CloseIcon from "@mui/icons-material/Close";

type Props = {
  children: React.ReactNode;
  title?: string;
  maxWidth?: any | string;
  open: boolean;
  fullWidth?: boolean;
  handleClose: () => void;
};

const CustomDialog = (props: Props) => {
  const {
    title,
    open,
    children,
    maxWidth = "xs",
    fullWidth = true,
    handleClose,
  } = props;

  return (
    <Dialog open={open} maxWidth={maxWidth} fullWidth={fullWidth}>
      <div className="p-4">
        <div className="flex justify-between items-center mb-4">
          <p className="text-xl font-bold">{title}</p>
          <CloseIcon
            onClick={handleClose}
            className="cursor-pointer hover:text-brand-300 text-md"
          />
        </div>
        <div>{children}</div>
      </div>
    </Dialog>
  );
};

export default CustomDialog;
