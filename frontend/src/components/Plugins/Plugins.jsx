import "./Plugins.css";

export default function Plugins({ onBack }) {

    const handleBack = () => {
        if (onBack) {
            onBack();
        }
    };


    return (
        <section className="plugins-panel">

            {/* HEADER */}
            <header className="plugins-header">

                <button
                    className="plugins-back-button"
                    onClick={handleBack}
                >
                    ← BACK
                </button>


                <span className="plugins-title">
                    PLUGIN MANAGER
                </span>


                <button
                    className="plugins-refresh-button"
                    onClick={() => {
                        console.log("[PLUGINS] Refresh requested");
                    }}
                >
                    REFRESH
                </button>

            </header>


            {/* CONTENT */}
            <main className="plugins-content">

                <div className="plugins-empty-state">

                    <div className="plugins-empty-title">
                        NO PLUGINS LOADED
                    </div>

                    <div className="plugins-empty-text">
                        PLUGIN INFORMATION WILL APPEAR HERE
                    </div>

                </div>

            </main>


            {/* FOOTER */}
            <footer className="plugins-footer">

                <span>
                    PLUGIN SYSTEM
                </span>

                <span>
                    STANDBY
                </span>

            </footer>

        </section>
    );
}