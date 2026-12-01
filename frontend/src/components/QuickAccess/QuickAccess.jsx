import "./QuickAccess.css";

import memoryIcon from "../../assets/icons/memory.svg";
import pluginIcon from "../../assets/icons/plugin.svg";


export default function QuickAccess({
    onMemory,
    onPlugins,
}) {

    const handleMemory = () => {

        if (onMemory) {
            onMemory();
        }

    };


    const handlePlugins = () => {

        if (onPlugins) {
            onPlugins();
        }

    };


    return (
        <section className="quick-access-panel">

            <div className="quick-access-header">
                <span>QUICK ACCESS</span>
            </div>


            <div className="quick-access-buttons">

                <button
                    className="quick-access-button"
                    onClick={handleMemory}
                >

                    <img
                        src={memoryIcon}
                        alt=""
                    />

                    <span>
                        MEMORY
                    </span>

                </button>


                <button
                    className="quick-access-button"
                    onClick={handlePlugins}
                >

                    <img
                        src={pluginIcon}
                        alt=""
                    />

                    <span>
                        PLUGINS
                    </span>

                </button>

            </div>

        </section>
    );
}