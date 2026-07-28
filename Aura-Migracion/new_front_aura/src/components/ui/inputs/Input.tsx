import { ChangeEvent } from "react";
import CloseIcon from "@mui/icons-material/Close";
import classNames from "classnames";

type Props = {
  placeholder?: string;
  type?: string;
  value: string | number;
  hasIcon?: boolean;
  disabled?: boolean;
  onChange: (e: ChangeEvent<HTMLInputElement>) => void;
  onIconClicked?: () => void;
};

const Input = (props: Props) => {
  const {
    placeholder,
    value,
    onChange,
    type = "text",
    onIconClicked,
    hasIcon = false,
    disabled = false,
  } = props;

  return (
    <div
      className={classNames(
        "flex items-center border p-1 px-3 rounded-md hover:border-blue-300",
        disabled && "bg-gray-200"
      )}
    >
      <input
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        className={classNames(
          "w-full focus:outline-none",
          disabled && "bg-gray-200"
        )}
        disabled={disabled}
      />
      {hasIcon && value && (
        <CloseIcon
          className="cursor-pointer text-slate-500 text-xl"
          onClick={onIconClicked}
        />
      )}
    </div>
  );
};

export default Input;
