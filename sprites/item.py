from math import sin
from util.support import *
from sprites.sprite import Sprite


class EntityItem(Sprite):
    def __init__(self, world, pos, item, amount, dura, image, groups):
        super().__init__(world, pos, image.copy(), groups, pg.Rect(4,4,56,56))
        # Item stats
        self.item = item
        self.amount = amount
        self.dura = dura

        # Spawn time
        self.time = pg.time.get_ticks()
    
    def update(self, dt):
        # Update image alpha
        x = 1 + (self.amount-1)**0.5
        self.image.set_alpha(min(256, abs(sin((pg.time.get_ticks()*x-self.time)/512))*512))

