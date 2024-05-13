# >>> PANEL
import pygame as pg, math
from util.support import *
from panel.panel import Panel
import items, blocks


def panel(name, i):
    PANEL = Panel(f"{name} channel")

    @PANEL.on_load
    def load(self):
        self.red = textr(f"{name.upper()} channel", self.font, UI['gray'],
        center=(128,256*.4))
        self.bar = pg.Rect(64, 256*.6-16, 128, 32)

        self.button = textr("Apply", self.font, UI['gray'],
            midtop=self.rect.midbottom + vec2(0, 4))
        self.button_bg = self.button[1].inflate(8, 8)
        self.rects.append(self.button_bg)

    @PANEL.on_open
    def open(self, block):
        self.x = self.world.rgb[i]

    @PANEL.on_input
    def input(self, k, m, dt):
        if m[0] and self.mouse_rel:
            if self.bar.collidepoint(self.mouse_rel):
                x = (self.mouse_rel.x-self.bar.x)/self.bar.w
                self.x = int(x*10+0.5)/10

    @PANEL.on_event
    def event(self, e):
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            if self.button_bg.collidepoint(self.world.mouse_pos):
                self.world.rgb[i] = self.x

    @PANEL.on_draw
    def draw(self):
        self.surface.blit(*self.red)
        color = [0,0,0]; color[i] = int(self.x*255)
        pg.draw.rect(self.surface, UI['light3'], self.bar)
        pg.draw.rect(self.surface, color, (*self.bar.topleft,self.bar.w*self.x,self.bar.h))
        
        pg.draw.rect(self.display, UI['light2'], self.button_bg)
        self.display.blit(*self.button)


    return PANEL
RED_PANEL = panel('Red',0)
GREEN_PANEL = panel('Green',1)
BLUE_PANEL = panel('Blue',2)

INVERT_PANEL = Panel(f"Color inversion")

@INVERT_PANEL.on_load
def load(self):
    self.text1 = textr("Status:", self.font, UI['gray'],
        center=(128,128))
    
    self.button = textr("Invert", self.font, UI['gray'],
        midtop=self.rect.midbottom + vec2(0, 4))
    self.button_bg = self.button[1].inflate(8, 8)
    self.rects.append(self.button_bg)

@INVERT_PANEL.on_event
def event(self, e):
    if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
        if self.button_bg.collidepoint(self.world.mouse_pos):
            self.world.rgb[3] = not self.world.rgb[3]

@INVERT_PANEL.on_draw
def draw(self):
    self.surface.blit(*self.text1)
    status = ('normal','invert')[self.world.rgb[3]]
    self.surface.blit(*textr(status, self.font, UI['light1' if status=='normal' else 'dark1'],
        midtop=self.text1[1].midbottom+vec2(0,4)))
    pg.draw.rect(self.display, UI['light2'], self.button_bg)
    self.display.blit(*self.button)
