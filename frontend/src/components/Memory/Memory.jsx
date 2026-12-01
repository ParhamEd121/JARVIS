import { useCallback, useEffect, useState } from "react";
import "./Memory.css";
import jarvisSocket from "../../bridge/JarvisSocket";

export default function Memory({ onBack }) {
    const [items, setItems] = useState([]);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState("");
    const [status, setStatus] = useState("LOADING MEMORY...");

    useEffect(() => {
        const unsubscribeLoaded = jarvisSocket.on("MEMORY_LOADED", (data) => {
            if (!data || !Array.isArray(data.items)) {
                setError("Invalid memory data received from Python.");
                setStatus("LOAD FAILED");
                setLoading(false);
                return;
            }

            setItems(data.items.map((item) => String(item)));
            setError("");
            setStatus("MEMORY LOADED");
            setLoading(false);
        });

        const unsubscribeSaved = jarvisSocket.on("MEMORY_SAVED", () => {
            setSaving(false);
            setError("");
            setStatus("CHANGES SAVED");
        });

        const unsubscribeError = jarvisSocket.on("MEMORY_ERROR", (data) => {
            const message = data?.message || "Memory operation failed.";
            setError(message);
            setStatus("OPERATION FAILED");
            setLoading(false);
            setSaving(false);
        });

        const sent = jarvisSocket.send("LOAD_MEMORY");
        if (!sent) {
            setError("Not connected to JARVIS. Reopen Memory after the connection is ready.");
            setStatus("NOT CONNECTED");
            setLoading(false);
        }

        return () => {
            unsubscribeLoaded();
            unsubscribeSaved();
            unsubscribeError();
        };
    }, []);

    const updateItem = useCallback((index, value) => {
        setItems((current) => current.map((item, itemIndex) => (
            itemIndex === index ? value : item
        )));
        setStatus("UNSAVED CHANGES");
    }, []);

    const addItem = () => {
        setItems((current) => [...current, ""]);
        setStatus("UNSAVED CHANGES");
    };

    const removeItem = (index) => {
        setItems((current) => current.filter((_, itemIndex) => itemIndex !== index));
        setStatus("UNSAVED CHANGES");
    };

    const handleSave = () => {
        if (saving || loading) return;

        setSaving(true);
        setError("");
        setStatus("SAVING...");

        const sent = jarvisSocket.send("SAVE_MEMORY", { items });
        if (!sent) {
            setSaving(false);
            setError("Not connected to JARVIS. Changes were not saved.");
            setStatus("SAVE FAILED");
        }
    };

    return (
        <section className="memory-editor-panel">
            <header className="memory-editor-header">
                <button className="memory-back-button" onClick={onBack}>
                    ← BACK
                </button>

                <span className="memory-editor-title">MEMORY EDITOR</span>

                <button
                    className="memory-save-button"
                    onClick={handleSave}
                    disabled={loading || saving}
                >
                    {saving ? "SAVING..." : "SAVE"}
                </button>
            </header>

            <main className="memory-editor-content">
                {loading ? (
                    <div className="memory-message">LOADING MEMORY FROM PYTHON...</div>
                ) : (
                    <>
                        {error && <div className="memory-error">{error}</div>}

                        <div className="memory-items-list">
                            {items.map((item, index) => (
                                <div className="memory-item-row" key={index}>
                                    <span className="memory-item-number">
                                        {String(index + 1).padStart(2, "0")}
                                    </span>
                                    <textarea
                                        className="memory-item-input"
                                        value={item}
                                        rows={Math.max(1, Math.ceil(item.length / 75))}
                                        aria-label={`Memory item ${index + 1}`}
                                        onChange={(event) => updateItem(index, event.target.value)}
                                    />
                                    <button
                                        className="memory-delete-button"
                                        onClick={() => removeItem(index)}
                                        aria-label={`Delete memory item ${index + 1}`}
                                        title="Delete memory"
                                    >
                                        ×
                                    </button>
                                </div>
                            ))}

                            {items.length === 0 && (
                                <div className="memory-message">NO MEMORY ITEMS. ADD ONE BELOW.</div>
                            )}
                        </div>

                        <button className="memory-add-button" onClick={addItem}>
                            + ADD MEMORY
                        </button>
                    </>
                )}
            </main>

            <footer className="memory-editor-footer">
                <span>{items.length} ITEMS</span>
                <span className={error ? "memory-status-error" : ""}>{error ? "ERROR" : status}</span>
            </footer>
        </section>
    );
}
