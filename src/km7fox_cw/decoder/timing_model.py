from km7fox_cw.timings import Timings

class TimingModel:
    def __init__(self, dynamic: bool=True, cpm: int=0, wpm: int=0):
        if not dynamic:
            assert cpm > 0 and wpm > 0 and wpm <= cpm, "Invalid cpm and wpm"
            self.timings = Timings()
            self.timings.update_timings(cpm, wpm)
            self.dit_ms = self.timings.dit
            self.dah_ms = self.timings.dah
            self.ready = True
        else:
            self.dit_ms = None
            self.dah_ms = None
            self.ready = False
        self.wpm = wpm
        self.cpm = cpm
        self.dynamic = dynamic
        
    def set_speed(self, cpm: int, wpm: int) -> None:
        assert not self.dynamic, "Can't set speed in dynamic mode"
        assert cpm > 0 and wpm > 0 and wpm <= cpm, "Invalid cpm and wpm"
        self.wpm = wpm
        self.cpm = cpm
        self.timings.update_timings(cpm, wpm)
        self.dit_ms = self.timings.dit
        self.dah_ms = self.timings.dah

    def try_bootstrap(self, down_durations: list[int]) -> bool:
        assert self.dynamic, "non-dynamic should not call try_bootstrap"
        for i, d1 in enumerate(down_durations):
            for d2 in down_durations[i + 1:]:
                short = min(d1, d2)
                long = max(d1, d2)

                if short == 0:
                    continue

                ratio = long / short

                if 2.5 <= ratio <= 3.5:
                    self.dit_ms = short
                    self.dah_ms = long
                    self.wpm = 1.2 / (self.dit_ms / 1000)
                    self.ready = True
                    self.refine_centers(down_durations)
                    return True
        return False

    def refine_centers(self, down_times):
        assert self.dynamic, "non-dynamic should not call refine_center"
        dits = []
        dahs = []

        # classify this batch using current centers
        for d in down_times:
            dit_err = abs(d - self.dit_ms) / self.dit_ms
            dah_err = abs(d - self.dah_ms) / self.dah_ms

            if dit_err < dah_err:
                dits.append(d)
            else:
                dahs.append(d)

        # don't update from a useless batch
        if not dits or not dahs:
            return False

        # proposed new centers
        new_dit = sum(dits) / len(dits)
        new_dah = sum(dahs) / len(dahs)

        # sanity check the proposed update
        ratio = new_dah / new_dit
        if not (2.2 <= ratio <= 4.2):
            return False

        # accept update
        self.dit_ms = new_dit
        self.dah_ms = new_dah
        self.wpm = 1.2 / (self.dit_ms / 1000)
        return True
        