import { useState } from "react";

const useInput = (initialValue: string | number = "") => {
  const [value, setValue] = useState(initialValue);

  const clearInput = () => {
    setValue("");
  };

  const handleChange = (event: { target: { value: string } }) => {
    const { target } = event;
    setValue(target.value);
  };

  return {
    value,
    onChange: handleChange,
    clearInput,
  };
};

export default useInput;
