type Props = {
  editable: boolean;
  setEditable: (value: boolean) => void;
  linea: string;
  setLinea: (val: string) => void;
  latitud: string;
  setLatitud: (val: string) => void;
  longitud: string;
  setLongitud: (val: string) => void;
};

const ToggleConsultaEditable = ({
  editable,
  setEditable,
  linea,
  setLinea,
  latitud,
  setLatitud,
  longitud,
  setLongitud,
}: Props) => {
  return (
    <div className="space-y-4">

      {/* Toggle */}
      <div className="flex items-center gap-2">
        <label className="relative inline-flex items-center cursor-pointer">
          <input
            type="checkbox"
            checked={editable}
            onChange={(e) => setEditable(e.target.checked)}
            className="sr-only peer"
          />
          <div className="w-11 h-6 bg-gray-200 rounded-full peer peer-checked:bg-blue-500 after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:after:translate-x-full"></div>
        </label>
        <span className="text-sm font-medium">Editar datos de consulta</span>
      </div>

      {/* Inputs visibles solo si editable */}
      {editable && (
  <div className="flex flex-wrap gap-4">
    {/* Línea */}
    <div className="flex-1 min-w-[180px]">
      <label className="block text-sm mb-1">Línea</label>
      <div className="flex items-center border rounded-md px-3 py-2">
        <input
          type="text"
          className="flex-grow outline-none"
          placeholder="1234567890"
          value={linea}
          onChange={(e) => setLinea(e.target.value)}
        />
        <span className="text-blue-500 pl-2">📱</span>
      </div>
    </div>

    {/* Latitud */}
    <div className="flex-1 min-w-[140px]">
      <label className="block text-sm mb-1">Latitud:</label>
      <div className="flex items-center border rounded-md px-3 py-2">
        <input
          type="text"
          className="flex-grow outline-none"
          placeholder="Ej: 4.65"
          value={latitud}
          onChange={(e) => setLatitud(e.target.value)}
        />
        <span className="text-purple-500 pl-2">📍</span>
      </div>
    </div>

    {/* Longitud */}
    <div className="flex-1 min-w-[140px]">
      <label className="block text-sm mb-1">Longitud:</label>
      <div className="flex items-center border rounded-md px-3 py-2">
        <input
          type="text"
          className="flex-grow outline-none"
          placeholder="Ej: -74.05"
          value={longitud}
          onChange={(e) => setLongitud(e.target.value)}
        />
        <span className="text-purple-500 pl-2">📍</span>
      </div>
    </div>
  </div>
)}

    </div>
  );
};

export default ToggleConsultaEditable;
