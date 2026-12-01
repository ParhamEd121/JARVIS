import { useEffect, useState } from "react";
import jarvisSocket from "./JarvisSocket";

export function useJarvisEvent(eventType, initialValue = null) {

    const [data, setData] = useState(initialValue);

    useEffect(() => {

        const unsubscribe = jarvisSocket.on(
            eventType,
            (eventData) => {
                setData(eventData);
            }
        );

        return unsubscribe;

    }, [eventType]);

    return data;
}