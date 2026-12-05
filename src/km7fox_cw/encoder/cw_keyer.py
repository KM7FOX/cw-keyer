from threading import Thread
from queue import Queue
from signal import pause

from km7fox_cw.encoder.straight_key_handler import StraightKeyHandler
from km7fox_cw.encoder.paddle_key_handler import PaddleKeyHandler
from km7fox_cw.decoder.timing_model import TimingModel
from km7fox_cw.decoder.decode import Decoder


class CWKeyer:
    def __init__(self, paddle=False):
        self.decoder_queue = Queue()
        self.timing = TimingModel()
        self.paddle = paddle
        
        if paddle:
            self.key_handler = PaddleKeyHandler(self.timing, self.decoder_queue, debug=False)
        else:
            self.key_handler = StraightKeyHandler(self.timing, self.decoder_queue, debug=False)
        self.key_daemon = Thread(target=self.key_handler.run, daemon=True)
        
    def set_speed(self, wpm):
        if self.paddle:
            self.key_handler.set_speed = wpm
        
    def run(self):
        self.key_daemon.start()
        decoder = Decoder(self.decoder_queue, self.timing).decode_stream()
        for text in decoder:
            yield text
            
    def stop(self):
        pass
    
    def set_settings(self, tone_on: bool=True, led_on: bool=True, on_air: bool=False):
        self.key_handler.set_settings(tone_on=tone_on, led_on=led_on, on_air=on_air)
        

