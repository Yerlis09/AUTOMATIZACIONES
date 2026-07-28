import classNames from "classnames";

type Props = {
  placeholder: string;
  variant?: 'login' | 'single';
  type?: string;
  value: string | number;
  icon: React.ReactNode;
  onChange: (event: React.ChangeEvent<HTMLInputElement>) => void;
  name?: string;
};

const FirstIconInput = (props: Props) => {
  const { placeholder, icon, value, type = 'text', onChange, name } = props;

  return (
    <div className="border border-gray-200 rounded-md flex group hover:border-brand-300 shadow-md">
      <div className={classNames('p-2 rounded-s-[0.3rem]')}>
        <span className="text-gray-300 group-hover:text-brand-300">{icon}</span>
      </div>
      <input
        type={type}
        placeholder={placeholder}
        className="w-full focus:outline-none px-2 rounded-md placeholder:text-md"
        value={value}
        onChange={onChange}
        name={name}
      />
    </div>
  );
};

export default FirstIconInput;
