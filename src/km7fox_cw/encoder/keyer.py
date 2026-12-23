from gpiozero import TonalBuzzer, LED, DigitalOutputDevice
from time import sleep

from km7fox_cw.encoder.gpio_assignments import assignments


class Keyer:
    tone_on = True
    led_on = True
    on_air = False
    tone = 500
    
    buzzer = None
    led = None
    tx_key = None

    @classmethod
    def initialize(cls) -> None:
        if cls.buzzer is None: 
            cls.buzzer = TonalBuzzer(assignments['buzzer'])
        if cls.led is None:
            cls.led = LED(assignments['led'])
        if cls.tx_key is None:
            cls.tx_key = DigitalOutputDevice(assignments['tx_key'], initial_value=False)
        
    @classmethod
    def close(cls) -> None:
        if cls.buzzer is not None:
            cls.buzzer.close()
            cls.buzzer = None
        if cls.led is not None:
            cls.led.close()
            cls.led = None
        if cls.tx_key is not None:
            cls.tx_key.close()
            cls.tx_key = None

    @classmethod
    def key_down(cls, timing: float=0.0) -> None:
        if cls.tone_on:
            cls.buzzer.play(cls.tone)
        if cls.led_on:
            cls.led.on()
        if cls.on_air:
            cls.tx_key.on()
        sleep(timing)
        
    @classmethod
    def key_up(cls, timing: float=0.0) -> None:
        cls.buzzer.stop()
        cls.led.off()
        cls.tx_key.off()
        sleep(timing)
        
    @classmethod
    def set_settings(cls, tone_on: bool=True, led_on: bool=True, on_air: bool=False, 
                     tone_freq: int=500) -> None:
        cls.tone_on = tone_on
        cls.led_on = led_on
        cls.on_air = on_air
        cls.tone = tone_freq
        
    @classmethod
    def get_settings(cls) -> dict:
        return {
            'tone_on': cls.tone_on,
            'led_on': cls.led_on,
            'on_air': cls.on_air,
            'tone_freq': cls.tone
        }
        
         