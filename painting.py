from support import *
from settings import *
from items import items
from panel import Panel

# PAINTING_PANEL PANEL
PAINTING_PANEL = Panel("Painting")
PW, PH = 8, 10
CANVAS_W = 256//PH*PH
CANVAS_H = PW*CANVAS_W//PH
SIZE = 256/len(COLORS)

@PAINTING_PANEL.on_load
def load(self):
    self.canvas = pg.Rect(0, 0, CANVAS_H, CANVAS_W)
    self.colors_rect = pg.Rect(CANVAS_H, 0, self.rect.w-CANVAS_H, 256)
    self.colors = {COLORS[c]: pg.Rect(self.colors_rect.x, i*SIZE, self.colors_rect.w, SIZE) for i,c in enumerate(COLORS)}
    self.color = COLORS['green']

@PAINTING_PANEL.on_quit
def quit(self):
    # update block image, reset color
    self.color = COLORS['green']
    self.block.image.blit(pg.transform.scale(self.block.data, vec2(self.block.data.get_size())*8), (0,0))

@PAINTING_PANEL.on_draw
def draw(self):
    # blit canvas
    self.surface.blit(pg.transform.scale(self.block.data, self.canvas.size), self.canvas)
    
    # draw color buttons
    for c, r in self.colors.items():
        pg.draw.rect(self.surface, c, r)
        if c == self.color:
            pg.draw.rect(self.surface, UI['dark1'], r, 4)

@PAINTING_PANEL.on_event
def event(self, e):
    # select color
    if e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and self.mouse_rel and self.colors_rect.collidepoint(self.mouse_rel):
        self.color = list(COLORS.values())[int((self.mouse_rel.y-self.colors_rect.y)//SIZE)]

@PAINTING_PANEL.on_input
def input(self, k, m, dt):
    # draw on surface
    if m[0] and self.mouse_rel and self.canvas.collidepoint(self.mouse_rel):
        pos = self.mouse_rel//(self.canvas.h//PH)
        pg.draw.rect(self.block.data, self.color, (*pos,1,1))