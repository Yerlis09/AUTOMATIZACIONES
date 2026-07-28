import classNames from "classnames";

/* Types */
import { ROLES } from "../../../types/loginTypes";
import { STATUS } from "../../../types/estimatesTypes";

const DytStatusButton = (props) => {
  const { status } = props;
  const role = localStorage.getItem("role");

  const getRoleStatus = () => {
    switch (role) {
      case ROLES.AuraUser:
        return status?.idStatusEstimatesPo;
      case ROLES.AuraTec:
        return status?.idStatusEstimate;
      case ROLES.AuraQA:
        return status?.idStatusEstimatesCloud;
      default:
        return null;
    }
  };

  const getBgColor = () => {
    switch (getRoleStatus()) {
      case STATUS.sentUser:
        return "bg-[#FFF4E5] text-[#8D8530] font-bold";
      case STATUS.budgetPending:
        return "bg-[#99A19B] text-white";
      case STATUS.sentCloud:
        return "bg-[#3498DB] text-white";
      case STATUS.deployPending:
        return "bg-[#98A19B] text-white";
      case STATUS.returned:
        return "bg-[#98A19B] text-white";
      case STATUS.completed:
        return "bg-[#28B463] text-white";
      case STATUS.rejected:
        return "bg-[#E74C3C] text-white";
      default:
        return "bg-black";
    }
  };

  return (
    <>
      {getRoleStatus() ? (
        <div>
          <button
            className={classNames("py-2 px-4 rounded-md text-xs", getBgColor())}
          >
            <p>{getRoleStatus()}</p>
          </button>
        </div>
      ) : null}
    </>
  );
};

export default DytStatusButton;
