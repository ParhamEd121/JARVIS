import { useEffect, useState } from "react";

import Core from "./components/Core/Core";
import Status from "./components/Status/Status";
import System from "./components/System/System";
import NetworkInfo from "./components/NetworkInfo/NetworkInfo";
import QuickAccess from "./components/QuickAccess/QuickAccess";
import OSInfo from "./components/OSInfo/OSInfo";

import Memory from "./components/Memory/Memory";
import Plugins from "./components/Plugins/Plugins";

import jarvisSocket
    from "./bridge/JarvisSocket";


function ExitButton() {
    const [exiting, setExiting] = useState(false);

    const handleExit = () => {
        if (exiting) return;
        const sent = jarvisSocket.send("EXIT");
        if (sent) setExiting(true);
    };

    return (
        <button
            type="button"
            onClick={handleExit}
            disabled={exiting}
            aria-label="Exit JARVIS"
            title="Exit JARVIS"
            style={{
                position: "fixed",
                top: "16px",
                right: "18px",
                zIndex: 9999,
                padding: "7px 12px",
                border: "1px solid rgba(160, 190, 210, 0.28)",
                borderRadius: "6px",
                background: "rgba(10, 18, 28, 0.72)",
                color: "#20c7e6",
                fontSize: "11px",
                letterSpacing: "1.5px",
                cursor: exiting ? "default" : "pointer",
                opacity: exiting ? 0.55 : 0.85,
                transition: "all 160ms ease",
            }}
        >
            {exiting ? "CLOSING..." : "EXIT"}
        </button>
    );
}


export default function App() {

    const [activeView, setActiveView] =
        useState("MAIN");


    useEffect(() => {

        jarvisSocket.connect();


        const unsubscribeConnection =
            jarvisSocket.on(
                "CONNECTION_CHANGED",
                (data) => {

                    console.log(
                        "[JARVIS]",
                        data
                    );

                }
            );


        return () => {

            unsubscribeConnection();

            jarvisSocket.disconnect();

        };

    }, []);


    useEffect(() => {

        const unsubscribeMemory =
            jarvisSocket.on(
                "OPEN_MEMORY",
                () => {

                    setActiveView("MEMORY");

                }
            );


        const unsubscribePlugins =
            jarvisSocket.on(
                "OPEN_PLUGINS",
                () => {

                    setActiveView("PLUGINS");

                }
            );


        return () => {

            unsubscribeMemory();
            unsubscribePlugins();

        };

    }, []);


    if (activeView === "MEMORY") {

        return (
            <div className="jarvis-app">
                <ExitButton />

                <Memory
                    onBack={() => setActiveView("MAIN")}
                />

            </div>
        );

    }


    if (activeView === "PLUGINS") {

        return (
            <div className="jarvis-app">
                <ExitButton />

                <Plugins
                    onBack={() => setActiveView("MAIN")}
                />

            </div>
        );

    }


    return (
        <div className="jarvis-app">
            <ExitButton />

            <main className="interface">

                <aside className="system-panel-area">

                    <div className="system-main">
                        <System />
                    </div>

                    <div className="os-info-area">
                        <OSInfo />
                    </div>

                </aside>


                <section className="core-area">
                    <Core />
                </section>


                <aside className="status-panel-area">

                    <div className="status-main">
                        <Status />
                    </div>

                    <div className="quick-access-area">

                        <QuickAccess
                            onMemory={() =>
                                setActiveView("MEMORY")
                            }

                            onPlugins={() =>
                                setActiveView("PLUGINS")
                            }
                        />

                    </div>

                </aside>


                <section className="network-area">
                    <NetworkInfo />
                </section>

            </main>

        </div>
    );
}