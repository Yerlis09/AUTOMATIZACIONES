import {Link, useNavigate} from "react-router-dom";

/* Components */
import {NotificationDropdown} from '../dropdown/NotificationDropdown';
import {UserDropDown} from '../dropdown/UserDropDown';
import {useEffect, useState} from "react";

const Navbar = (props: {
    brandText: string;
    secondary?: boolean | string;
}) => {
    const {brandText} = props;
    const sessionTimeoutSeconds = parseInt(localStorage.getItem("sessionTimer"));

    const navigate = useNavigate();
    const [timer, setTimer] = useState(null);
    const [timeRemaining, setTimeRemaining] = useState(sessionTimeoutSeconds);

    console.log("session timer count: " + (timeRemaining / 60).toFixed(0) + " minutes left.")

    useEffect(() => {
        startTimer();

        return () => {
            cancelTimer();
        };
    }, []);

    const startTimer = () => {
        const timerId = setInterval(() => {
            setTimeRemaining(prevTime => {
                if (prevTime <= 0) {
                    clearLocalStorage();
                    return 0;
                } else {
                    return prevTime - 1;
                }
            });
        }, 1000);

        setTimer(timerId);
    };

    const cancelTimer = () => {
        clearInterval(timer);
    };

    const resetTimer = () => {
        setTimeRemaining(sessionTimeoutSeconds);
    };

    const clearLocalStorage = () => {
        localStorage.removeItem("auth_token");
        localStorage.removeItem("email");
        localStorage.removeItem("role");
        localStorage.removeItem("sessionTimer");
        navigate('/login');
    };

    const handleUserInteraction = () => {
        resetTimer();
    };

    useEffect(() => {
        window.addEventListener('click', handleUserInteraction);
        window.addEventListener('mousemove', handleUserInteraction);
        window.addEventListener('keypress', handleUserInteraction);

        return () => {
            window.removeEventListener('click', handleUserInteraction);
            window.removeEventListener('mousemove', handleUserInteraction);
            window.removeEventListener('keypress', handleUserInteraction);
        };
    }, []);

    return (
        <nav
            className="sticky top-4 z-40 flex flex-row flex-wrap items-center justify-between rounded-xl bg-white/10 p-2 backdrop-blur-xl">
            <div className="ml-[6px]">
                <div className="h-6 w-[224px] pt-1">
                    <a
                        className="text-sm font-normal text-navy-700 hover:underline"
                        href=" "
                    >
                        Dashboard
                        <span className="mx-1 text-sm text-navy-700 hover:text-navy-700">
              {" "}
                            /{" "}
            </span>
                    </a>
                    <Link
                        className="text-sm font-normal capitalize text-navy-700 hover:underline"
                        to="#"
                    >
                        {brandText}
                    </Link>
                </div>
                <p className="shrink text-[33px] capitalize text-navy-700">
                    <Link
                        to="#"
                        className="font-bold capitalize hover:text-navy-700"
                    >
                        {brandText}
                    </Link>
                </p>
            </div>

            <div
                className="relative flex px-6 py-3 gap-6 flex-grow items-center justify-around rounded-full bg-white shadow-xl shadow-shadow-500 md:flex-grow-0">
                {/*{"Timer Sesión: "}{timeRemaining}{"- Variable Timer: "}{sessionTimeoutSeconds}*/}
                <NotificationDropdown/>
                <UserDropDown/>
            </div>
        </nav>
    );
};

export default Navbar;
