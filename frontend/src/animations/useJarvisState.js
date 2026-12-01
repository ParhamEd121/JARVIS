import { useEffect, useState } from "react";

import animationController
    from "./AnimationController";


export default function useJarvisState() {

    const [state, setState] = useState(
        animationController.getState()
    );


    useEffect(() => {

        const unsubscribe =
            animationController.subscribe(
                setState
            );

        return unsubscribe;

    }, []);


    return state;
}