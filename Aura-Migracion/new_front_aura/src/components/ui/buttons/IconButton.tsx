import classNames from "classnames";

type Variant = "onlyIcon" | "iconText" | "onlyText";

type Props = {
  onClick: () => void;
  variant?: Variant;
  icon?: React.ReactNode;
  text?: string | JSX.Element;
  classes?: string;
  disabled?: boolean;
};

const IconButton = (props: Props) => {
  const { variant = "onlyText", icon, onClick, text, classes, disabled = false } = props;

  const getClasses = () => {
    switch (variant) {
      case "onlyIcon":
        return "rounded-full";
      case "iconText":
        return "rounded-md";
      case "onlyText":
        return "rounded-md";
      default:
        break;
    }
  };

  return (
    <button
      className={classNames(
        "p-1 flex items-center justify-center border border-blue-500 text-blue-500 group hover:bg-brand-300 disabled:bg-gray-200",
        classes,
        getClasses()
      )}
      onClick={onClick}
      disabled={disabled}
    >
      <span className="group-hover:text-white text-[12px] text-gray-400">
        {icon}
      </span>
      <span className="group-hover:text-white text-gray-500">{text}</span>
    </button>
  );
};

export default IconButton;
