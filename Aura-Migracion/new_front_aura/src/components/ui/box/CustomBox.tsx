type Props = {
  product: any;
  onClick: (product: any) => void;
};

const CustomBox = (props: Props) => {
  const { product, onClick } = props;
  return (
    <div
      className="text-left shadow-md bg-white border rounded w-full max-w-xl overflow-hidden p-3 hover:border hover:border-blue-300 cursor-pointer h-[120px]"
      onClick={() => onClick(product)}
    >
      <h1 className="font-bold text-slate-800">{product?.resourcesTypeName}</h1>
      <p className="text-ellipsis overflow-hidden">
        {product?.description?.length > 80
          ? product?.description?.slice(0, 80) + "..."
          : product?.description}
      </p>
    </div>
  );
};

export default CustomBox;
