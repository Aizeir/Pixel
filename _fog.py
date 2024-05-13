import pygame as pg
from settings import *
from support import *
from random import randint, random
from shaders.shader import Shader

FOG_START    = 16  *60 *1000
FOG_DURATION = 1.5 *60 *1000
FOG_DELAY    = 8   *60 *1000
FOG_SPAWN    = 4 * FPS

class Fog:
    def __init__(self, world, data):
        self.world = world
        self.display = world.display

        self.active = False
        self.last_time = data[0]
        fog_time = data[1]-self.last_time if data[1] else FOG_START
        self.next_fog = self.last_time + fog_time
        self.start_timer = Timer(fog_time, self.start).activate()
        self.stop_timer = Timer(FOG_DURATION, self.stop)

    def start(self):
        self.active = True
        self.stop_timer.activate()

    def stop(self):
        self.active = False
        delay = FOG_DELAY
        self.next_fog = self.last_time + pg.time.get_ticks() + delay
        self.start_timer.duration = delay
        self.start_timer.activate()

    def save(self):
        return [self.last_time+pg.time.get_ticks(), self.next_fog]

    def update(self, dt):
        if self.active and randint(1, round(FOG_SPAWN*dt)) == 1:
            vec = vec2(random()-0.5, random()-0.5).normalize() * randint(TILESIZE,TILESIZE*2)
            pos = self.world.player.pos + vec
            self.world.spawn_monster(pos, 'slime')
        self.start_timer.update()
        self.stop_timer.update()