from threading import Thread
from queue import Queue
from signal import pause

from km7fox_cw.encoder.straight_key_handler import StraightKeyHandler
from km7fox_cw.encoder.paddle_key_handler import PaddleKeyHandler
from km7fox_cw.decoder.timing_model import TimingModel
from km7fox_cw.decoder.decode import Decoder


class CWKeyer:
    def __init__(self):
        self.decoder_queue = Queue()
        self.paddle = False
        self.running = False
        self.key_daemon = None
        
    def set_mode(self, mode: str, wpm: int=13):
        if self.key_daemon and self.key_daemon.is_alive():
            self.key_handler.stop()
            self.key_daemon.join(timeout=0.1) 
        
        if mode == 'paddle':
            self.paddle = True
            self.timing = TimingModel(wpm=wpm)
            self.key_handler = PaddleKeyHandler(self.timing, self.decoder_queue, wpm)
        elif mode == 'straight':
            self.paddle = False
            self.timing = TimingModel()
            self.key_handler = StraightKeyHandler(self.timing, self.decoder_queue)
        self.key_daemon = Thread(target=self.key_handler.run, daemon=True)
        
    def get_mode(self) -> str:
        return 'paddle' if self.paddle else 'straight'
        
    def set_speed(self, wpm: int):
        if self.paddle:
            self.timing.set_speed(wpm)
            self.key_handler.set_speed(wpm)
            
    def get_speed(self) -> int:
        return int(self.timing.wpm)
        
    def run(self):
        self.key_daemon.start()
        decoder = Decoder(self.decoder_queue, self.timing, self.paddle).decode_stream()
        for text in decoder:
            yield text
    
    def set_settings(self, tone_on: bool=True, led_on: bool=True, on_air: bool=False):
        self.key_handler.set_settings(tone_on=tone_on, led_on=led_on, on_air=on_air)
        

