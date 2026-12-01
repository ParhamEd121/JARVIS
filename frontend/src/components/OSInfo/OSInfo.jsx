import "./OSInfo.css";

import { useJarvisEvent } from "../../bridge/useJarvis";

export default function OSInfo() {

    const system = useJarvisEvent("SYSTEM_UPDATE");

    const os = system?.os;
    const cpu = system?.cpu;
    const gpu = system?.gpu;
    const memory = system?.memory;

    return (
        <section className="os-info-panel">

            <div className="os-info-header">

                <span>
                    OS INFO
                </span>

                <span className="os-info-status">
                    SYSTEM
                </span>

            </div>


            <div className="os-info-content">

                <InfoItem
                    label="OS"
                    value={os?.name ?? "--"}
                />

                <InfoItem
                    label="CPU"
                    value={getCpuName(cpu)}
                />

                <InfoItem
                    label="GPU"
                    value={getGpuName(gpu)}
                />

                <InfoItem
                    label="RAM"
                    value={formatBytes(memory?.total)}
                />

            </div>

        </section>
    );
}


/* =========================================
   INFO ITEM
========================================= */

function InfoItem({ label, value }) {

    return (
        <div className="os-info-item">

            <span className="os-info-label">
                {label}
            </span>

            <span className="os-info-value">
                {value || "--"}
            </span>

        </div>
    );
}


/* =========================================
   CPU
========================================= */

function getCpuName(cpu) {

    if (!cpu?.name) {
        return "--";
    }

    let name = cpu.name;

    name = name
        .replace(/\(R\)/gi, "")
        .replace(/\(TM\)/gi, "")
        .replace(/CPU/gi, "")
        .replace(/Processor/gi, "")
        .replace(/\s+/g, " ")
        .trim();


    /*
        Examples:

        Intel(R) Core(TM) i5-12400F CPU
        ↓
        Intel Core i5-12400F

        AMD Ryzen 5 5600X Processor
        ↓
        AMD Ryzen 5 5600X
    */

    return name;
}


/* =========================================
   GPU
========================================= */

function getGpuName(gpu) {

    if (!gpu?.available) {
        return "NVIDIA GPU";
    }

    if (!gpu?.name) {
        return "NVIDIA GPU";
    }

    return gpu.name
        .replace(/\s+/g, " ")
        .trim();
}


/* =========================================
   RAM
========================================= */

function formatBytes(bytes) {

    if (!bytes) {
        return "--";
    }

    const gigabytes =
        bytes / (1024 ** 3);

    return `${Math.round(gigabytes)} GB`;
}