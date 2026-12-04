from gpiozero import Button
from signal import pause
from queue import Queue
from threading import Thread, Event
from time import sleep

from km7fox_cw.decoder.events import EventQueue
from km7fox_cw.decoder.timing_model import TimingModel
from km7fox_cw.encoder.keyer import Keyer
from km7fox_cw.encoder.gpio_assignments import assignments


class PaddleKeyHandler:
    def __init__(self, timing: TimingModel, decoder_queue: Queue, debug: bool=False):
        self.timing = timing
        self.decoder_queue = decoder_queue
        self.debug = debug

        self.event_queue = EventQueue(
            timing, decoder_queue, debug=debug
        )

        self.tip = Button(
            assignments['tip_key'],
            pull_up=True,
            bounce_time=0.05
        )
        self.ring = Button(
            assignments['ring_key'],
            pull_up=True,
            bounce_time=0.05
        )

        self.stop_event = Event()
        self.key_thread = None
        

    def key_down(self, length):
        self.stop_event.set()
        self.stop_event = Event()

        self.key_thread = Thread(
            target=self._run_generator,
            args=(length, self.stop_event),
            daemon=True
        )
        self.key_thread.start()
        

    def key_up(self):
        self.stop_event.set()
        

    def _run_generator(self, length, stop_event):
        keyed = False

        try:
            for state in self._generate_events(
                0.09, length, stop_event
            ):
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
                

    def _generate_events(self, time_unit, length, stop_event):
        while not stop_event.is_set():
            yield True
            sleep(time_unit * length)

            yield False
            sleep(time_unit)
            
            
    def run(self):
        self.tip.when_activated = lambda: self.key_down(1)
        self.ring.when_activated = lambda: self.key_down(3)

        self.tip.when_deactivated = self.key_up
        self.ring.when_deactivated = self.key_up

        pause()