from util.support import *
from sprites.sprite import Sprite


class Pixels(pg.sprite.Sprite):
    def __init__(self, rect, pixels, pixel_size, groups):
        """ The pixel particle class """
        super().__init__(groups)
        # Pixels
        self.pixels = pixels
        self.pixel_size = pixel_size

        # Absolute positions
        for px in self.pixels:
            px[0] += rect.x
            px[1] += rect.y

        # Rect
        self.rect = rect
        self.hitbox = self.rect

        # Time
        self.floor = rect.bottom
        self.time = pg.time.get_ticks()
    
    def collect(self, char, px, is_player):
        """ collect pixels to a character """
        # Make pixel go to character
        px[2] = char.rect.x-px[0]
        px[3] = -PIX_MY

        # Check if collectable
        if px[6]: return False
        if not is_player: return False
        
        # Set as collected
        px[6] = True

        # Add to pixel stat
        if px[5] == None:
            char.pixels += 1
        else:
            char.shiny_pixels[px[5]] += 1
        
        return True

    def draw(self, display, offset):
        for x,y,_mx,_my,color,_type,_coll,*_ in self.pixels:
            pg.draw.rect(display, color, (x-offset.x,y-offset.y,self.pixel_size,self.pixel_size))

    def update(self, dt):
        # Timer
        if pg.time.get_ticks() - self.time >= PIX_TIME:
            self.kill()

        # Update pixels
        for px in self.pixels:
            # Move pixels
            px[0] += px[2]*dt
            px[1] += px[3]*dt
            
            # Gravity
            px[3] += GRAVITY

            # Rebond
            if px[1] >= self.floor and px[3] >= 0:
                px[3] = -PIX_MX *FPS*dt
                px[2] /= 2      *FPS*dt

   