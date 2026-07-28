import { useState, useRef, useEffect } from "react";

const NotesCard = ({ incidentData }) => {
  const [expandido, setExpandido] = useState(false);
  const contentRef = useRef(null);
  const [contentHeight, setContentHeight] = useState("auto");

  const excludedKeys = [
    "Cliente",
    "Línea Afectada",
    "Tipificación",
    "Originador",
    "Fecha creación",
    "Días transcurridos",
    "Latitud",
    "Longitud",
    "Status",
  ];

  useEffect(() => {
    if (contentRef.current) {
      const fullHeight = contentRef.current.scrollHeight;
      setContentHeight(expandido ? fullHeight : fullHeight / 3);
    }
  }, [expandido, incidentData]);

  return (
    <div className="bg-white rounded-md shadow-md p-4 relative">
      <div
        ref={contentRef}
        style={{
          maxHeight: contentHeight,
          overflow: "hidden",
          transition: "max-height 0.3s ease",
        }}
      >
        {Object.entries(incidentData.data)
          .filter(([key]) => !excludedKeys.includes(key))
          .map(([key, value]) => (
            <p key={key} className="mb-2">
              <b>{key}:</b> {String(value)}
            </p>
          ))}
      </div>

      <button
        onClick={() => setExpandido(!expandido)}
        className="mt-4 text-blue-600 hover:underline"
      >
        {expandido ? "Ocultar" : "Ver más"}
      </button>
    </div>
  );
};

export default NotesCard;
