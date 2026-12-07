from threading import Thread
from queue import Queue
from signal import pause

from km7fox_cw.encoder.straight_key_handler import StraightKeyHandler
from km7fox_cw.encoder.paddle_key_handler import PaddleKeyHandler
from km7fox_cw.decoder.timing_model import TimingModel
from km7fox_cw.decoder.decode import Decoder


class CWKeyer:
    def __init__(self, paddle: bool=False, wpm: int=13):
        self.decoder_queue = Queue()
        self.paddle = paddle
                
        if paddle:
            self.timing = TimingModel(wpm=wpm)
            self.key_handler = PaddleKeyHandler(self.timing, self.decoder_queue, wpm)
        else:
            self.timing = TimingModel()
            self.key_handler = StraightKeyHandler(self.timing, self.decoder_queue)
        self.key_daemon = Thread(target=self.key_handler.run, daemon=True)
            
    def get_speed(self):
        return int(self.timing.wpm)
        
    def run(self):
        self.key_daemon.start()
        decoder = Decoder(self.decoder_queue, self.timing, self.paddle).decode_stream()
        for text in decoder:
            yield text
            
    def stop(self):
        pass
    
    def set_settings(self, tone_on: bool=True, led_on: bool=True, on_air: bool=False):
        self.key_handler.set_settings(tone_on=tone_on, led_on=led_on, on_air=on_air)
        

