import classNames from "classnames";
import React from "react";

type Props = {
  children: React.ReactNode;
  className?: string;
};

const Card: React.FC<Props> = (props) => {
  const { children, className = '' } = props;
  return (
    <div className={classNames(className, "shadow-md shadow-shadow-500 p-4 rounded-md bg-white relative")}>
      {children}
    </div>
  );
};

export default Card;
