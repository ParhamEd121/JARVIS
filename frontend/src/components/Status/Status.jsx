import "./Status.css";

import microphoneIcon from "../../assets/icons/microphone.svg";
import memoryIcon from "../../assets/icons/memory.svg";
import shieldIcon from "../../assets/icons/shield.svg";
import terminalIcon from "../../assets/icons/terminal.svg";

export default function Status() {
    return (
        <section className="status-panel">

            <div className="status-header">

                <div>
                    <span className="status-kicker">
                        STATUS
                    </span>

                    <h2>
                        JARVIS STATE
                    </h2>
                </div>

            </div>


            <div className="status-list">

                <StatusItem
                    icon={shieldIcon}
                    name="CORE"
                    state="READY"
                />

                <StatusItem
                    icon={microphoneIcon}
                    name="VOICE"
                    state="STANDBY"
                />

                <StatusItem
                    icon={memoryIcon}
                    name="MEMORY"
                    state="READY"
                />

                <StatusItem
                    icon={terminalIcon}
                    name="MCP"
                    state="CONNECTED"
                />

            </div>


            <div className="status-footer">

                <span className="status-dot"></span>

                <span>
                    ALL SYSTEMS NOMINAL
                </span>

            </div>

        </section>
    );
}


function StatusItem({ icon, name, state }) {

    return (
        <div className="status-item">

            <div className="status-item-main">

                <div className="status-icon">
                    <img src={icon} alt="" />
                </div>

                <div className="status-name">

                    <span>
                        {name}
                    </span>

                    <small>
                        SERVICE
                    </small>

                </div>

            </div>


            <div className="status-state">

                <span className="status-state-dot"></span>

                <span>
                    {state}
                </span>

            </div>

        </div>
    );
}