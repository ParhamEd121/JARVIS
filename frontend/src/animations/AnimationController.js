// =========================================
// JARVIS ANIMATION CONTROLLER
// =========================================

class AnimationController {

    constructor() {

        this.state = "READY";

        this.listeners = new Set();

    }


    // =====================================
    // GET STATE
    // =====================================

    getState() {

        return this.state;

    }


    // =====================================
    // SET STATE
    // =====================================

    setState(newState) {

        if (!newState) {
            return;
        }

        if (this.state === newState) {
            return;
        }

        this.state = newState;

        this.notify();

    }


    // =====================================
    // LISTEN
    // =====================================

    subscribe(callback) {

        if (typeof callback !== "function") {
            return () => {};
        }

        this.listeners.add(callback);

        callback(this.state);

        return () => {

            this.listeners.delete(callback);

        };

    }


    // =====================================
    // NOTIFY
    // =====================================

    notify() {

        this.listeners.forEach(
            callback => callback(this.state)
        );

    }

}


const animationController =
    new AnimationController();


export default animationController;