from gpiozero import TonalBuzzer, LED, DigitalOutputDevice
from time import sleep

from km7fox_cw.morse import MORSE_CODE
from km7fox_cw.paddle_timings import Timings
from km7fox_cw.encoder.keyer import Keyer


class CWTransmitter:
    def __init__(self):
        self.reverse_morse = {value: key for key, value in MORSE_CODE.items()}
        self.timings = Timings()
        Keyer.initialize()
        
    def set_speed(self, cpm, wpm):
        self.timings.update_timings(cpm, wpm) 
        
    def send(self, message: str) -> None:
        message = message.upper() + '#'
        
        for i in range(len(message)):
            char = message[i]
            if char == '#':
                Keyer.key_up()
            elif char == ' ':
                Keyer.key_up(self.timings.word_space / 1000)
            else:
                code = self.reverse_morse.get(char)
                if code is None:
                    raise ValueError()
                code += '/'
                
                for element in code:
                    if element != '/':   
                        timing = self.timings.dah if element == '-' else self.timings.dit
                        Keyer.key_down(timing / 1000)
                        
                    if element == '/':
                        if message[i+1] in [' ', '#']:
                            break
                        Keyer.key_up(self.timings.char_space / 1000)
                    else:
                        Keyer.key_up(self.timings.dit / 1000)
                
    def set_settings(self, tone_on: bool=True, led_on: bool=True, on_air: bool=False, tone_freq: int=500):
        Keyer.set_settings(tone_on=tone_on, led_on=led_on, on_air=on_air, tone_freq=tone_freq)
                