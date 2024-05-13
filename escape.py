from panel import Panel
from support import *


ESCAPE_PANEL = Panel("Laptop")

@ESCAPE_PANEL.on_load
def load(self):
    self.step = textr("Next: Escape ?", self.font, UI["white"], 
        center=(128,16))
    self.require = textr("Req.pixels:", self.font, UI["gray"], 
        center=(128,96))
    self.require2 = textr("1K/axis: 1B PX", self.font, UI["light3"], 
        center=(128,128))
    
    self.escape_rect = pg.Rect(64, 192, 128, 32)

    # IF ESCAPED
    self.escaped = textr("You escaped !", self.font, UI["gray"], 
        center=(128,128))
    self.to_continue = textr("click to continue", self.font, UI['light3'],
        center=(128, 192))
    self.to_mainmenu = textr("ESC to quit", self.font, UI['light3'],
        center=(128, 224))
        

@ESCAPE_PANEL.on_event
def event(self, e):
    CLICK = e.type == pg.MOUSEBUTTONDOWN and self.mouse_rel and e.button==1
    if self.world.escaped:
        if CLICK:
            self.quit()
        elif e.type == pg.KEYDOWN and e.key == K_QUIT:
            self.world.quit()

    elif CLICK and self.player.pixels >= 1000000000 and self.escape_rect.collidepoint(self.mouse_rel):
        self.player.pixels -= 1000000000
        self.world.quit(True)

@ESCAPE_PANEL.on_draw
def draw(self):
    if self.world.escaped:
        self.surface.blit(*self.escaped)
        self.surface.blit(*self.to_continue)
        self.surface.blit(*self.to_mainmenu)
        return
    
    percent = min(1, self.player.pixels/1000000000)
    # ESCAPE BUTTON
    pg.draw.rect(self.surface, UI['light1'], self.escape_rect)
    pixel_rect = self.escape_rect.copy()
    pixel_rect.w *= percent
    pg.draw.rect(self.surface, UI['light3'], pixel_rect)
    
    # escape text
    escape = textr("[ESCAPE]", self.font, UI['white' if percent==1 else 'gray'], 
        center=self.escape_rect.center)

    # TEXTS
    self.surface.blit(*self.step)
    self.surface.blit(*self.require)
    self.surface.blit(*self.require2)
    self.surface.blit(*escape)