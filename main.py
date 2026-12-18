"""Entry point for MEMORYX – Interactive Logical-to-Physical Address Translation Simulator."""

import ctypes
import sys

from gui.app import MemoryXApp


def _enable_windows_dpi_awareness() -> None:
    """Ensure crisp rendering on high-DPI Windows displays."""
    if sys.platform.startswith("win"):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def main() -> None:
    _enable_windows_dpi_awareness()
    app = MemoryXApp()
    app.mainloop()


if __name__ == "__main__":
    main()
