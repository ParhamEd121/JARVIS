import keyboard
import time


class InputController:

    def __init__(self):
        self._cancelled = False
        self._enter = False

        keyboard.add_hotkey("esc", self._on_cancel)
        keyboard.add_hotkey("enter", self._on_enter)

    def _on_cancel(self):
        self._cancelled = True

    def _on_enter(self):
        self._enter = True

    def wait_for_enter(self):
        """
        Wait until ENTER is pressed.
        """
        self._enter = False

        while not self._enter:
            time.sleep(0.02)

        self._enter = False

    def enter_pressed(self) -> bool:
        """
        Returns True only once after ENTER.
        """
        if self._enter:
            self._enter = False
            return True

        return False

    def is_cancelled(self) -> bool:
        """
        Returns True if ESC has been pressed.
        """
        return self._cancelled

    def reset(self):
        """
        Reset controller state.
        """
        self._cancelled = False
        self._enter = False