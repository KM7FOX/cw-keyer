from gpiozero import Button
from signal import pause
from queue import Queue
from threading import Lock, Timer, Event

from km7fox_cw.decoder.events import EventQueue
from km7fox_cw.straight_timings import TimingModel
from km7fox_cw.encoder.keyer import Keyer
from km7fox_cw.encoder.gpio_assignments import assignments


class StraightKeyHandler:
    def __init__(self, timing: TimingModel, decoder_queue: Queue):
        self.timing = timing
        self.decoder_queue = decoder_queue
        
        self.event_queue = EventQueue(self.decoder_queue, timing=self.timing)
        self.key = Button(assignments['tip_key'], pull_up=True, bounce_time=0.05)
        
        self.timeout_seconds = 2.0
        self.timer = None
        self.timer_lock = Lock()
        
        Keyer.initialize()
        
    def run(self, shutdown_event: Event):
        def key_down():
            Keyer.key_down()
            self.event_queue.enqueue_event('DOWN')
            
            with self.timer_lock:
                if self.timer is not None:
                    self.timer.cancel()

            self.timer = Timer(self.timeout_seconds, _force_key_up)
            self.timer.daemon = True
            self.timer.start()

        def key_up():
            Keyer.key_up()
            self.event_queue.enqueue_event('UP')
            
            with self.timer_lock:
                if self.timer is not None:
                    self.timer.cancel()
                    self.timer = None
            
        def _force_key_up():
            with self.timer_lock:
                self.timer = None
                
            print("Key-down timeout: forcing transmitter release")
            Keyer.key_up(timing=0.5)
            self.event_queue.enqueue_event("UP")

        self.key.when_activated = key_down
        self.key.when_deactivated = key_up
        
        shutdown_event.wait()
    
        self.key.close()
        Keyer.close()
        with self.timer_lock:
            if self.timer is not None:
                self.timer.cancel()
                self.timer = None
        
    def set_settings(self, tone_on: bool=True, led_on: bool=True, on_air: bool=False, tone_freq: int=500):
        Keyer.set_settings(tone_on=tone_on, led_on=led_on, on_air=on_air, tone_freq=tone_freq)
        
    def get_settings(self) -> dict:
        return Keyer.get_settings()

    def get_speed(self):
        return int(self.timing.wpm)
        
