import "./System.css";

import cpuIcon from "../../assets/icons/cpu.svg";
import ramIcon from "../../assets/icons/ram.svg";
import gpuIcon from "../../assets/icons/gpu.svg";
import diskIcon from "../../assets/icons/hard-drive.svg";

import { useJarvisEvent } from "../../bridge/useJarvis";

export default function System() {

    const system = useJarvisEvent("SYSTEM_UPDATE");

    const cpu = system?.cpu;
    const memory = system?.memory;
    const gpu = system?.gpu;
    const disk = system?.disk;

    return (
        <section className="system-panel">

            <div className="panel-header">

                <div>
                    <span className="panel-kicker">
                        SYSTEM
                    </span>

                    <h2>
                        HARDWARE
                    </h2>
                </div>

                <span className="panel-indicator">
                    LOCAL
                </span>

            </div>


            <div className="hardware-list">

                <HardwareItem
                    icon={cpuIcon}
                    name="CPU"
                    value={cpu?.usage}
                    unit="%"
                />

                <HardwareItem
                    icon={ramIcon}
                    name="RAM"
                    value={memory?.percent}
                    unit="%"
                />

                <HardwareItem
                    icon={gpuIcon}
                    name="GPU"
                    value={gpu?.usage}
                    unit="%"
                />

                <HardwareItem
                    icon={diskIcon}
                    name="DISK"
                    value={disk?.percent}
                    unit="%"
                />

            </div>


            <div className="system-footer">

                <div className="system-state">

                    <span className="state-dot"></span>

                    <span>
                        SYSTEM READY
                    </span>

                </div>

                <span className="system-local">
                    LOCAL MACHINE
                </span>

            </div>

        </section>
    );
}


function HardwareItem({
    icon,
    name,
    value,
    unit
}) {

    return (
        <div className="hardware-item">

            <div className="hardware-main">

                <div className="hardware-icon">

                    <img
                        src={icon}
                        alt=""
                    />

                </div>


                <div className="hardware-name">

                    <span>
                        {name}
                    </span>

                    <small>
                        MONITORING
                    </small>

                </div>

            </div>


            <div className="hardware-value">

                <strong>
                    {value ?? "--"}
                </strong>

                <span>
                    {unit}
                </span>

            </div>

        </div>
    );
}