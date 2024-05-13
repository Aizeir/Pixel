import pygame as pg, math
from panel.rgb import RED_PANEL,GREEN_PANEL,BLUE_PANEL,INVERT_PANEL
from panel.panel import Panel
from panel.escape import ESCAPE_PANEL
from panel.upgrade import GCS, UPGRADE_PANEL

from util.support import *
import items, blocks

# mot "passworld"

# PANEL
PASSWORD_PANEL = Panel("Laptop")
DIGITS = 4

PANELS = {
    'u':UPGRADE_PANEL,
    'r':RED_PANEL,
    'g':GREEN_PANEL,
    'b':BLUE_PANEL,
    'i':INVERT_PANEL,
    't':UPGRADE_PANEL,
    'e':ESCAPE_PANEL,
}

def password(self):
    return textr(self.pass_text,self.font,UI['white'],center=(128,128))


@PASSWORD_PANEL.on_load
def load(self):
    self.char_password = None
    self.pass_text = ""
    self.password = password(self)
    self.enter = textr("Enter password:",self.font,UI['gray'],
        center=(128,100))
    
@PASSWORD_PANEL.on_open
def open(self, block):
    # player password
    if block.data == "player":
        self.char_password = self.player.password
        return
    # character password
    for char in self.world.chars:
        if char.name == block.data:
            self.char_password = char.password
            break
    # free
    else:
        self.overlay.set_panel(PANELS[CHARS_LAPTOP.get(self.block.data,'u')], self.block)
    
@PASSWORD_PANEL.on_input
def input(self, k, m, dt):
    pass

@PASSWORD_PANEL.on_event
def event(self, e):
    # Validate
    if e.type == pg.KEYDOWN and e.key == pg.K_RETURN:
        if self.pass_text == str(self.char_password):
            self.player.spawn_pos = self.player.rect.topleft
            self.overlay.set_panel(PANELS[CHARS_LAPTOP.get(self.block.data,'u')], self.block)
        
    # Input write
    if e.type == pg.TEXTINPUT and e.text.isdigit() and len(self.pass_text) < DIGITS:
        self.pass_text += e.text
        self.password = password(self)
        
    if e.type == pg.KEYDOWN and e.key == pg.K_BACKSPACE and self.pass_text:
        self.pass_text = self.pass_text[:-1]
        self.password = password(self)

@PASSWORD_PANEL.on_draw
def draw(self):
    # input
    bg = self.password[1].inflate((FONT/2,FONT/2))
    pg.draw.rect(self.surface, UI['gray'], bg)
    self.surface.blit(*self.password)
    self.surface.blit(*self.enter)

@PASSWORD_PANEL.on_quit
def quit(self):
    self.pass_text = ""
    self.password = password(self)