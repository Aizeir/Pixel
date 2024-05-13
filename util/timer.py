import pygame as pg


class Timer:
    def __init__(self, duration, callback=None):
        self.duration = duration
        self.callback = callback
        self.start_time = 0
        self.active = False

    def activate(self):
        self.active = True
        self.start_time = pg.time.get_ticks()
        return self

    def deactivate(self):
        self.active = False
        self.start_time = 0

    def percent(self, default=1):
        if self.active:
            return (pg.time.get_ticks()-self.start_time)/self.duration
        else: return default

    def update(self):
        if self.active:
            if pg.time.get_ticks() - self.start_time >= self.duration:
                self.deactivate()
                if self.callback:
                    self.callback()