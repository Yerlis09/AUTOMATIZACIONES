const IncidentCard = ({ incidentData }) => {
  const excludedKeys = ['Notas', 'Status'];

  return (
    <div className="bg-white rounded-md shadow-md p-4">
      <h3 className="text-lg font-semibold mb-4">Información Incidente</h3>
      {Object.entries(incidentData.data)
        .filter(([key]) => !excludedKeys.includes(key))
        .map(([key, value]) => (
          <p key={key}><b>{key}:</b> {String(value)}</p>
        ))}
    </div>
  );
};

export default IncidentCard;