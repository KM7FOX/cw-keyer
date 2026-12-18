from gpiozero import Button
from signal import pause
from queue import Queue
from threading import Thread, Event
from time import sleep

from km7fox_cw.decoder.events import EventQueue
from km7fox_cw.decoder.timing_model import TimingModel
from km7fox_cw.encoder.keyer import Keyer
from km7fox_cw.encoder.gpio_assignments import assignments
from km7fox_cw.timings import Timings


class PaddleKeyHandler:
    def __init__(self, timing: TimingModel, decoder_queue: Queue):
        self.timing = timing
        self.decoder_queue = decoder_queue
        self.farns_timings = Timings()

        self.event_queue = EventQueue(timing, self.decoder_queue, dynamic=False)
        self.tip = Button(assignments['tip_key'], pull_up=True, bounce_time=0.02)
        self.ring = Button(assignments['ring_key'], pull_up=True, bounce_time=0.02)

        self.stop_event = Event()
        self.key_thread = None
        
        Keyer.initialize()
        
        
    def set_speed(self, cpm: int, wpm: int) -> None:
        self.farns_timings.update_timings(cpm, wpm)
        
        
    def get_speed(self):
        return self.farns_timings.char_per_minute, self.farns_timings.words_per_minute
        

    def key_down(self, length):
        self.stop_event.set()
        self.stop_event = Event()

        self.key_thread = Thread(target=self._run_generator,                     
            args=(length, self.stop_event),
            daemon=True
        )
        self.key_thread.start()
        

    def key_up(self):
        self.stop_event.set()
        

    def _run_generator(self, length, stop_event):
        keyed = False

        try:
            for state in self._generate_events(length, stop_event):
                if state != keyed:
                    keyed = state

                    if keyed:
                        Keyer.key_down()
                        self.event_queue.enqueue_event('DOWN')
                    else:
                        Keyer.key_up()
                        self.event_queue.enqueue_event('UP')
        finally:
            if keyed:
                Keyer.key_up()
                self.event_queue.enqueue_event('UP')
                

    def _generate_events(self, length, stop_event):
        while not stop_event.is_set():
            duration = self.farns_timings.dah if length == 3 else self.farns_timings.dit
            yield True
            sleep(duration / 1000)

            yield False

            if stop_event.wait(self.farns_timings.dit / 1000):
                break
            
            
    def run(self, shutdown_event: Event):
        self.tip.when_activated = lambda: self.key_down(1)
        self.ring.when_activated = lambda: self.key_down(3)

        self.tip.when_deactivated = self.key_up
        self.ring.when_deactivated = self.key_up

        shutdown_event.wait()
        
        self.stop_event.set()

        if self.key_thread and self.key_thread.is_alive():
            self.key_thread.join()

        self.tip.close()
        self.ring.close()
        Keyer.close()
            
    def set_settings(self, tone_on: bool=True, led_on: bool=True, on_air: bool=False):
        Keyer.set_settings(tone_on=tone_on, led_on=led_on, on_air=on_air)   
        
            
        