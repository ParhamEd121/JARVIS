import { useEffect, useState } from "react";
import "./Header.css";

import internetIcon from "../../assets/icons/internet.svg";

export default function Header() {

    const [currentTime, setCurrentTime] = useState(new Date());

    useEffect(() => {

        const timer = setInterval(() => {
            setCurrentTime(new Date());
        }, 1000);

        return () => clearInterval(timer);

    }, []);

    const time = currentTime.toLocaleTimeString(
        undefined,
        {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
            hour12: false,
        }
    );

    const date = currentTime.toLocaleDateString(
        undefined,
        {
            month: "short",
            day: "2-digit",
            year: "numeric",
        }
    ).toUpperCase();

    return (
        <header className="jarvis-header">

            {/* JARVIS LOGO */}

            <div className="header-logo">

                <div className="logo-core">
                    <div className="logo-core-inner"></div>
                </div>

                <div className="logo-text">
                    JARVIS
                </div>

            </div>


            {/* HEADER SPACER */}

            <div className="header-spacer"></div>


            {/* CONNECTION */}

            <div className="header-connection">

                <img
                    className="connection-icon"
                    src={internetIcon}
                    alt=""
                />

                <div className="connection-info">

                    <strong>
                        ONLINE
                    </strong>

                    <small>
                        CONNECTED
                    </small>

                </div>

            </div>


            {/* CLOCK */}

            <div className="header-clock">

                <div className="clock-time">
                    {time}
                </div>

                <div className="clock-date">
                    {date}
                </div>

            </div>


            {/* USER */}

            <div className="header-user">

                <span className="user-status"></span>

                <span className="user-name">
                    USER
                </span>

            </div>

        </header>
    );
}