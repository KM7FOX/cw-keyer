from threading import Thread, Event
from queue import Queue
from signal import pause

from km7fox_cw.encoder.straight_key_handler import StraightKeyHandler
from km7fox_cw.encoder.paddle_key_handler import PaddleKeyHandler
from km7fox_cw.straight_timings import TimingModel
from km7fox_cw.decoder.decode import Decoder
from km7fox_cw.paddle_timings import Timings


class CWKeyer:
    def __init__(self):
        self.decoder_queue = Queue()
        self.paddle = False
        self.running = False
        self.key_daemon = None
        self.shut_down_event = Event()
        self.farns_timings = Timings()
        
    def set_mode(self, mode: str):       
        if mode == 'paddle':
            self.paddle = True
            self.key_handler = PaddleKeyHandler(self.decoder_queue)
            self.timing = None
        elif mode == 'straight':
            self.paddle = False
            self.timing = TimingModel()
            self.key_handler = StraightKeyHandler(self.timing, self.decoder_queue)
        self.key_daemon = Thread(target=self.key_handler.run, args=(self.shut_down_event,), daemon=True)
        
    def get_mode(self) -> str:
        return 'paddle' if self.paddle else 'straight'
        
    def set_speed(self, cpm: int=0, wpm: int=0):
        assert cpm > 0 and wpm > 0 and wpm <= cpm, "Invalid parameters"
        self.farns_timings.update_timings(cpm, wpm)
            
    def get_speed(self) -> int:
       return self.farns_timings.char_per_minute, self.farns_timings.words_per_minute
    
    def get_est_speed(self) -> int:
        if self.paddle:
            return self.farns_timings.words_per_minute
        else:
            return round(self.timing.wpm) if self.timing.ready else 0
        
    def run(self):
        self.key_daemon.start()
        decoder = Decoder(self.decoder_queue, self.timing, self.paddle).decode_stream(self.shut_down_event)
        for text in decoder:
            yield text
            
    def stop(self):
        self.shut_down_event.set()
        if self.key_daemon and self.key_daemon.is_alive():
            self.key_daemon.join(timeout=0.1)
    
    def set_settings(self, tone_on: bool=True, led_on: bool=True, on_air: bool=False, tone_freq: int=500):
        self.key_handler.set_settings(tone_on=tone_on, led_on=led_on, on_air=on_air, tone_freq=tone_freq)
        
    def get_settings(self) -> dict:
        return self.key_handler.get_settings()


