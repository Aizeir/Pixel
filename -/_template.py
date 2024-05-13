# >>> PANEL
import pygame as pg, math
from util.support import *
from panel.panel import Panel
import items, blocks

# PANEL
_PANEL = Panel(".")


@_PANEL.on_load
def load(self):
    pass

@_PANEL.on_input
def input(self, k, m, dt):
    pass

@_PANEL.on_event
def event(self, e):
    pass

@_PANEL.on_draw
def draw(self):
    pass

@_PANEL.on_quit
def quit(self):
    pass