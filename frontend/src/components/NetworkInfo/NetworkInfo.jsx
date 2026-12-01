import "./NetworkInfo.css";

import { useJarvisEvent } from "../../bridge/useJarvis";


export default function NetworkInfo() {

    const network = useJarvisEvent(
        "NETWORK_UPDATE"
    );


    const ip = network?.ip;

    const ping = network?.ping;

    const online = network?.online;


    return (
        <section className="network-panel">

            {/* =====================================
                HEADER
            ===================================== */}

            <div className="network-header">

                <span>
                    NETWORK
                </span>


                <span
                    className={
                        `network-status ${
                            online
                                ? "online"
                                : "offline"
                        }`
                    }
                >
                    {online
                        ? "ONLINE"
                        : "OFFLINE"
                    }
                </span>

            </div>


            {/* =====================================
                CONTENT
            ===================================== */}

            <div className="network-content">


                {/* IP ADDRESS */}

                <div className="network-item">

                    <span className="network-label">
                        IP ADDRESS
                    </span>


                    <span className="network-value">

                        {ip || "--"}

                    </span>

                </div>


                {/* PING */}

                <div className="network-item">

                    <span className="network-label">
                        PING
                    </span>


                    <span className="network-value">

                        {ping != null
                            ? `${ping} ms`
                            : "--"
                        }

                    </span>

                </div>


            </div>

        </section>
    );
}