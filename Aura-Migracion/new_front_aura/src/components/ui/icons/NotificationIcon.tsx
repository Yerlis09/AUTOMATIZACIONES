import NotificationsOutlinedIcon from "@mui/icons-material/NotificationsOutlined";

/* Store */
import { useResourcesStore } from "../../../stores";

export const NotificationIcon = () => {
  const notification = useResourcesStore((state) => state.notification);

  return (
    <div className="flex">
      <NotificationsOutlinedIcon />
      {notification?.total !== 0 ? (
        <span className="relative flex h-2 w-2">
          <span className="animate-ping absolute right-2 inline-flex h-full w-full rounded-full bg-sky-400 opacity-75"></span>
          <span className="relative inline-flex right-2 rounded-full h-2 w-2 bg-sky-500"></span>
        </span>
      ) : null}
    </div>
  );
};
