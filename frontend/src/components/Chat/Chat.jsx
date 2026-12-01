import { useEffect, useState } from "react";
import "./Chat.css";

import sendIcon from "../../assets/icons/send.svg";
import microphoneIcon from "../../assets/icons/microphone.svg";
import stopIcon from "../../assets/icons/stop.svg";

import jarvisSocket from "../../bridge/JarvisSocket";

export default function Chat() {

    const [message, setMessage] = useState("");
    const [voiceMode, setVoiceMode] = useState(false);
    const [busy, setBusy] = useState(false);
    const [messages, setMessages] = useState([]);

    function getCurrentTime() {

        return new Date().toLocaleTimeString(
            [],
            {
                hour: "2-digit",
                minute: "2-digit",
                second: "2-digit"
            }
        );
    }

    // =========================================
    // SOCKET LISTENERS
    // =========================================

    useEffect(() => {

        const unsubscribeJarvis =
            jarvisSocket.on(
                "JARVIS_MESSAGE",
                (data) => {

                    if (!data) {
                        return;
                    }

                    const text =
                        typeof data === "string"
                            ? data
                            : data.message;

                    if (!text) {
                        return;
                    }

                    setMessages(
                        (currentMessages) => [
                            ...currentMessages,
                            {
                                sender: "JARVIS",
                                message: text,
                                time: getCurrentTime()
                            }
                        ]
                    );
                }
            );

        const unsubscribeTranscription =
            jarvisSocket.on(
                "USER_TRANSCRIPTION",
                (data) => {

                    if (!data) {
                        return;
                    }

                    const text =
                        typeof data === "string"
                            ? data
                            : data.message;

                    if (!text) {
                        return;
                    }

                    setMessages(
                        (currentMessages) => [
                            ...currentMessages,
                            {
                                sender: "USER",
                                message: text,
                                time: getCurrentTime()
                            }
                        ]
                    );
                }
            );

        const unsubscribeVoiceStopped =
            jarvisSocket.on(
                "VOICE_STOPPED",
                () => {
                    setVoiceMode(false);
                }
            );

        const unsubscribeOperationStarted =
            jarvisSocket.on(
                "OPERATION_STARTED",
                () => {
                    setBusy(true);
                }
            );

        const unsubscribeOperationFinished =
            jarvisSocket.on(
                "OPERATION_FINISHED",
                () => {
                    setBusy(false);
                    setVoiceMode(false);
                }
            );

        return () => {
            unsubscribeJarvis();
            unsubscribeTranscription();
            unsubscribeVoiceStopped();
            unsubscribeOperationStarted();
            unsubscribeOperationFinished();
        };

    }, []);

    // =========================================
    // SEND TEXT
    // =========================================

    function handleSend() {
        if (busy) {
            const sent = jarvisSocket.send("STOP");
            if (!sent) {
                setBusy(false);
                setVoiceMode(false);
            }
            return;
        }

        const text = message.trim();
        if (!text) return;

        setMessages((currentMessages) => [
            ...currentMessages,
            {
                sender: "USER",
                message: text,
                time: getCurrentTime()
            }
        ]);

        const sent = jarvisSocket.send("USER_MESSAGE", { message: text });
        setMessage("");
        if (sent) setBusy(true);
    }

    // =========================================
    // VOICE
    // =========================================

    function handleVoice() {
        if (voiceMode) {
            setVoiceMode(false);
            jarvisSocket.send("VOICE_STOP");
            return;
        }

        if (busy) return;

        setVoiceMode(true);
        const sent = jarvisSocket.send("VOICE_START");
        if (sent) {
            setBusy(true);
        } else {
            setVoiceMode(false);
        }
    }

    // =========================================
    // KEYBOARD
    // =========================================

    function handleKeyDown(event) {

        if (
            event.key === "Enter"
        ) {

            handleSend();
        }
    }

    // =========================================
    // UI
    // =========================================

    return (

        <section className="chat-panel">

            <div className="chat-header">

                <span className="chat-title">
                    CHAT CONSOLE
                </span>

                <span className="chat-status">
                    {voiceMode
                        ? "VOICE"
                        : "TEXT"}
                </span>

            </div>

            <div className="chat-content">

                {messages.map(
                    (item, index) => (

                        <div
                            className={
                                `chat-message ${
                                    item.sender === "USER"
                                        ? "user"
                                        : "jarvis"
                                }`
                            }
                            key={index}
                        >

                            <span className="message-label">

                                {item.sender === "USER"
                                    ? "YOU"
                                    : "JARVIS"}

                            </span>

                            <p>
                                {item.message}
                            </p>

                            <span className="message-time">

                                {item.time}

                            </span>

                        </div>

                    )
                )}

            </div>

            <div className="chat-input-area">

                <div
                    className={
                        `chat-input-box ${
                            voiceMode
                                ? "voice-active"
                                : ""
                        }`
                    }
                >

                    {voiceMode ? (

                        <span className="voice-message">
                            LISTENING FOR COMMAND...
                        </span>

                    ) : (

                        <input
                            type="text"
                            value={message}
                            onChange={
                                (event) =>
                                    setMessage(
                                        event.target.value
                                    )
                            }
                            onKeyDown={
                                handleKeyDown
                            }
                            placeholder="Type a message..."
                        />

                    )}

                    <button
                        className={`send-button ${busy ? "stop-mode" : ""}`}
                        onClick={handleSend}
                        type="button"
                        title={busy ? "Stop current operation" : "Send message"}
                        aria-label={busy ? "Stop current operation" : "Send message"}
                    >
                        <img
                            src={busy ? stopIcon : sendIcon}
                            alt={busy ? "Stop" : "Send"}
                        />
                    </button>

                </div>

                <button
                    className={
                        `voice-button ${
                            voiceMode
                                ? "active"
                                : ""
                        }`
                    }
                    onClick={handleVoice}
                    type="button"
                >

                    <img
                        src={microphoneIcon}
                        alt="Voice"
                    />

                </button>

            </div>

        </section>
    );
}