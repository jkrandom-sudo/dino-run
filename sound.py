"""Terminal-bell sound."""
from __future__ import annotations

import sys


class Sound:
    def __init__(self, enabled: bool = True, volume: int = 1, output=None) -> None:
        self.enabled = enabled
        self.volume = max(0, min(3, volume))
        self._out = output if output is not None else sys.stdout

    def set_enabled(self, enabled: bool) -> None: self.enabled = enabled
    def set_volume(self, vol: int) -> None: self.volume = max(0, min(3, vol))

    def _emit(self, count: int) -> None:
        if not self.enabled or self.volume == 0: return
        try:
            self._out.write("\a" * (count * self.volume))
            self._out.flush()
        except Exception: pass

    def jump(self) -> None: self._emit(1)
    def crash(self) -> None: self._emit(3)
    def milestone(self) -> None: self._emit(2)
