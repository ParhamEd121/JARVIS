import { useEffect, useState } from "react";

import "./Core.css";
import Chat from "../Chat/Chat";

import animationController
    from "../../animations/AnimationController";

import { useJarvisEvent } from "../../bridge/useJarvis";


export default function Core() {

    /* ========================================
       TICKS
    ======================================== */

    const ticks = Array.from(
        { length: 72 },
        (_, i) => i
    );


    /* ========================================
       CORE STATE
    ======================================== */

    const [coreState, setCoreState] = useState(
        animationController.getState()
    );


    /* ========================================
       PYTHON STATE
    ======================================== */

    const stateEvent = useJarvisEvent(
        "STATE_CHANGED"
    );


    /* ========================================
       LISTEN TO ANIMATION CONTROLLER
    ======================================== */

    useEffect(() => {

        const unsubscribe =
            animationController.subscribe(
                (state) => {
                    setCoreState(state);
                }
            );


        return unsubscribe;

    }, []);


    /* ========================================
       PYTHON → ANIMATION CONTROLLER
    ======================================== */

    useEffect(() => {

        if (!stateEvent?.state) {
            return;
        }


        const newState =
            stateEvent.state.toUpperCase();


        /*
         * Python is now the source of truth.
         *
         * Example:
         *
         * READY
         * LISTENING
         * THINKING
         * PROCESSING
         * SPEAKING
         * ERROR
         */

        animationController.setState(
            newState
        );


    }, [stateEvent]);


    /* ========================================
       STATE CLASS
    ======================================== */

    const stateClass =
        `state-${coreState.toLowerCase()}`;


    return (

        <section
            className={`core-panel ${stateClass}`}
            data-state={coreState}
        >


            {/* ========================================
                HEADER
            ======================================== */}

            <div className="core-header">

                <span>
                    JARVIS
                </span>

                <span>
                    CORE
                </span>

            </div>


            {/* ========================================
                CORE VISUALIZER
            ======================================== */}

            <div className="core-visualizer">


                {/* ====================================
                    AMBIENT GLOW
                ==================================== */}

                <div className="core-glow"></div>


                {/* ====================================
                    MAIN SVG HUD
                ==================================== */}

                <svg
                    className="core-hud"
                    viewBox="0 0 600 600"
                    aria-hidden="true"
                >


                    {/* ====================================
                        OUTER CIRCLE SYSTEM
                    ==================================== */}

                    <circle
                        cx="300"
                        cy="300"
                        r="285"
                        className="hud-ring hud-ring-faint"
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="265"
                        className="hud-ring hud-ring-dashed"
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="245"
                        className="hud-ring hud-ring-thin"
                    />


                    {/* ====================================
                        TICK MARKS
                    ==================================== */}

                    <g className="hud-ticks">

                        {ticks.map((tick) => {

                            const angle =
                                tick * 5;

                            const major =
                                tick % 6 === 0;


                            return (

                                <line
                                    key={tick}

                                    x1="300"

                                    y1={
                                        major
                                            ? "30"
                                            : "39"
                                    }

                                    x2="300"

                                    y2={
                                        major
                                            ? "52"
                                            : "45"
                                    }

                                    transform={
                                        `rotate(${angle} 300 300)`
                                    }

                                    className={
                                        major
                                            ? "hud-tick hud-tick-major"
                                            : "hud-tick"
                                    }
                                />

                            );

                        })}

                    </g>


                    {/* ====================================
                        RADIAL GRID
                    ==================================== */}

                    <g className="hud-radials">

                        {[0, 45, 90, 135].map(
                            (angle) => (

                                <line
                                    key={angle}

                                    x1="300"
                                    y1="48"

                                    x2="300"
                                    y2="552"

                                    transform={
                                        `rotate(${angle} 300 300)`
                                    }
                                />

                            )
                        )}

                    </g>


                    {/* ====================================
                        LARGE OUTER ARCS
                    ==================================== */}

                    <circle
                        cx="300"
                        cy="300"
                        r="225"

                        className="
                            hud-arc
                            hud-arc-large
                        "

                        strokeDasharray="310 1100"
                        strokeDashoffset="20"
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="225"

                        className="
                            hud-arc
                            hud-arc-large
                        "

                        strokeDasharray="170 1240"
                        strokeDashoffset="-390"
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="225"

                        className="
                            hud-arc
                            hud-arc-large
                        "

                        strokeDasharray="100 1310"
                        strokeDashoffset="-760"
                    />


                    {/* ====================================
                        MID RINGS
                    ==================================== */}

                    <circle
                        cx="300"
                        cy="300"
                        r="205"

                        className="
                            hud-ring
                            hud-ring-medium
                        "
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="185"

                        className="
                            hud-ring
                            hud-ring-dotted
                        "
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="165"

                        className="
                            hud-ring
                            hud-ring-medium
                        "
                    />


                    {/* ====================================
                        MID ARCS
                    ==================================== */}

                    <circle
                        cx="300"
                        cy="300"
                        r="190"

                        className="
                            hud-arc
                            hud-arc-medium
                        "

                        strokeDasharray="115 1080"
                        strokeDashoffset="-100"
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="190"

                        className="
                            hud-arc
                            hud-arc-medium
                        "

                        strokeDasharray="70 1125"
                        strokeDashoffset="-520"
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="190"

                        className="
                            hud-arc
                            hud-arc-medium
                        "

                        strokeDasharray="145 1050"
                        strokeDashoffset="-900"
                    />


                    {/* ====================================
                        INNER SYSTEM
                    ==================================== */}

                    <circle
                        cx="300"
                        cy="300"
                        r="145"

                        className="
                            hud-ring
                            hud-ring-inner
                        "
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="125"

                        className="
                            hud-ring
                            hud-ring-faint
                        "
                    />


                    {/* ====================================
                        INNER ARCS
                    ==================================== */}

                    <circle
                        cx="300"
                        cy="300"
                        r="135"

                        className="
                            hud-arc
                            hud-arc-inner
                        "

                        strokeDasharray="80 770"
                        strokeDashoffset="0"
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="135"

                        className="
                            hud-arc
                            hud-arc-inner
                        "

                        strokeDasharray="55 795"
                        strokeDashoffset="-300"
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="135"

                        className="
                            hud-arc
                            hud-arc-inner
                        "

                        strokeDasharray="100 750"
                        strokeDashoffset="-600"
                    />


                    {/* ====================================
                        CENTER TARGET
                    ==================================== */}

                    <circle
                        cx="300"
                        cy="300"
                        r="82"

                        className="
                            hud-center-ring
                        "
                    />

                    <circle
                        cx="300"
                        cy="300"
                        r="74"

                        className="
                            hud-center-ring
                            hud-center-ring-inner
                        "
                    />


                    {/* ====================================
                        CENTER CROSSHAIR
                    ==================================== */}

                    <line
                        x1="300"
                        y1="205"
                        x2="300"
                        y2="225"

                        className="
                            hud-crosshair
                        "
                    />

                    <line
                        x1="300"
                        y1="375"
                        x2="300"
                        y2="395"

                        className="
                            hud-crosshair
                        "
                    />

                    <line
                        x1="205"
                        y1="300"
                        x2="225"
                        y2="300"

                        className="
                            hud-crosshair
                        "
                    />

                    <line
                        x1="375"
                        y1="300"
                        x2="395"
                        y2="300"

                        className="
                            hud-crosshair
                        "
                    />


                    {/* ====================================
                        SMALL TARGET MARKERS
                    ==================================== */}

                    <circle
                        cx="300"
                        cy="65"
                        r="3"
                        className="hud-dot"
                    />

                    <circle
                        cx="535"
                        cy="300"
                        r="3"
                        className="hud-dot"
                    />

                    <circle
                        cx="300"
                        cy="535"
                        r="3"
                        className="hud-dot"
                    />

                    <circle
                        cx="65"
                        cy="300"
                        r="3"
                        className="hud-dot"
                    />


                    {/* ====================================
                        SMALL ORBIT MARKERS
                    ==================================== */}

                    <circle
                        cx="460"
                        cy="140"
                        r="2"
                        className="hud-dot-small"
                    />

                    <circle
                        cx="140"
                        cy="460"
                        r="2"
                        className="hud-dot-small"
                    />

                    <circle
                        cx="465"
                        cy="465"
                        r="2"
                        className="hud-dot-small"
                    />

                    <circle
                        cx="135"
                        cy="135"
                        r="2"
                        className="hud-dot-small"
                    />

                </svg>


                {/* ====================================
                    CENTER LABEL
                ==================================== */}

                <div className="core-center">

                    <span className="core-name">
                        JARVIS
                    </span>

                </div>

            </div>


            {/* ========================================
                CHAT
            ======================================== */}

            <div className="core-chat">

                <Chat />

            </div>


            {/* ========================================
                CORE INFORMATION
            ======================================== */}

            <div className="core-info">


                <div className="core-info-item">

                    <span>
                        STATE
                    </span>

                    <strong>
                        {coreState}
                    </strong>

                </div>


                <div className="core-info-item">

                    <span>
                        MODE
                    </span>

                    <strong>
                        STANDBY
                    </strong>

                </div>


                <div className="core-info-item">

                    <span>
                        VOICE
                    </span>

                    <strong>
                        ACTIVE
                    </strong>

                </div>

            </div>

        </section>

    );

}