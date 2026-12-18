from dataclasses import dataclass
from threading import Lock

@dataclass
class Timings:
    char_per_minute: int = 13
    words_per_minute: int = 13

    _instance = None
    _lock = Lock()

    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                orig_init = cls.__init__

                def init_once(self, *a, **kw):
                    if not getattr(self, "_initialized", False):
                        orig_init(self, *a, **kw)
                        self._initialized = True

                cls.__init__ = init_once
                cls._instance = instance
            return cls._instance
    
    @property
    def _dit_ms(self) -> float:
        return 1200.0 / self.char_per_minute

    @property
    def _multiplier(self) -> float:
        if self.words_per_minute >= self.char_per_minute:
            return 1.0
        den = 50.0 * self.char_per_minute / self.words_per_minute - 31.0
        return den / 19.0

    @property
    def dit(self) -> int:
        return int(self._dit_ms)

    @property
    def dah(self) -> int:
        return int(3.0 * self._dit_ms)

    @property
    def char_space(self) -> int:
        return int(3.0 * self._multiplier * self._dit_ms)

    @property
    def word_space(self) -> int:
        return int(7.0 * self._multiplier * self._dit_ms)
    
    def update_timings(self, cpm: int, wpm: int) -> None:
        assert cpm > 0 and wpm > 0 and wpm <= cpm, "wpm must be <= cpm"
        with self._lock:
            self.char_per_minute = cpm
            self.words_per_minute = wpm
        
        
        
        
    

    