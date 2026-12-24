from queue import Queue, Empty
from threading import Event
from time import monotonic

from km7fox_cw.straight_timings import TimingModel
from km7fox_cw.morse import MORSE_CODE
from km7fox_cw.paddle_timings import Timings


ELEMENT_THRESHOLD_SCALAR = 2.0
WORD_GAP_THRESHOLD_SCALAR = 5.0
EOM_SCALAR = 10
MESSAGE_TIMEOUT = 3

class Decoder:
    def __init__(self, decoder_queue: Queue, timing: TimingModel, paddle: bool=False):
        self.decoder_queue = decoder_queue
        self.timing = timing
        self.paddle = paddle
        self.farns_timings = Timings()
        
    def decode_stream(self, shutdown_event: Event):
        event_buffer = []
        sending = False
        last_event_time = monotonic()

        while not shutdown_event.is_set():
            if not self.paddle and not self.timing.ready:
                continue

            try:
                timeout = (
                    WORD_GAP_THRESHOLD_SCALAR * self.timing.dit_ms
                    if not self.paddle
                    else self.farns_timings.word_space
                )

                event = self.decoder_queue.get(timeout=timeout / 1000)

            except Empty:
                if event_buffer:
                    yield self._get_char(event_buffer) + " "
                    event_buffer.clear()

                if sending and monotonic() - last_event_time > MESSAGE_TIMEOUT:
                    sending = False
                    yield "<EOM>"

            else:
                last_event_time = monotonic()
                token = self._classify_event(event)

                if token in (".", "-"):
                    event_buffer.append(token)
                    sending = True

                elif token in ("<EOC>", "<EOW>") and event_buffer:
                    yield self._get_char(event_buffer) + (
                        " " if token == "<EOW>" else ""
                    )
                    event_buffer.clear()
                    
    def _get_char(self, event_buffer: list[str]) -> str:
        code = "".join(event_buffer)
        event_buffer.clear()
        return MORSE_CODE.get(code, "*")
                    
    def _classify_event(self, event) -> str:
        if not self.paddle:
            if event.state == "DOWN":
                return "-" if event.duration_ms > ELEMENT_THRESHOLD_SCALAR * self.timing.dit_ms else "."

            if event.duration_ms > WORD_GAP_THRESHOLD_SCALAR * self.timing.dit_ms:
                return "<EOW>"
            elif event.duration_ms > ELEMENT_THRESHOLD_SCALAR * self.timing.dit_ms:
                return "<EOC>"
            else:
                return ""
        else:
            if event.state == "DOWN":
                return "-" if event.duration_ms == self.farns_timings.dah else "."
            
            if event.duration_ms >= self.farns_timings.word_space:
                return "<EOW>"
            elif event.duration_ms >= self.farns_timings.char_space:
                return "<EOC>"
            
            else:
                return ""
            

    

