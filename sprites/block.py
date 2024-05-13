from random import choice
from util.support import *
from sprites.sprite import Sprite
import items, blocks


class Block(Sprite):
    def __init__(self, world, block, pos, groups, health=None, data="", drops=()):
        anim = world.graphics['blocks'][block.idx]
        self.block = block
        super().__init__(world, pos, anim, groups, block.hitbox, health=health, drops=drops)

        # Data   
        self.idx = block.idx
        self.type = block.type
        self.data = block.load(self, data)

        # Position
        self.pos = vec2(self.hitbox.center)

        # Shiny pixels
        self.shiny = None
        if block.shiny and world.upgrade_axis and randint(1, SHINY_PROBA) == 1:
            self.shiny = Shiny(self, world)
            self.update_pixel_list()

    def interact(self, plr):
        """ Interact with block. """
        self.block.on_interact(self, self.world)
        return True

    def damage(self, sprite, amount):
        res = super().damage(sprite, amount)
        if res == DMG_HURT:
            sounds.pixel_dmg.play()
        return res
    
    def update_pixel_list(self):
        """ Update pixel list regarding shiny. """
        for px in self.pixel_list:
            # Check if pixel is shiny
            if px[0:2] not in self.shiny.pixels: return
            
            # Update pixel
            px[5] = self.shiny.axis
            px[4] = self.shiny.image.get_at(px[0:2])

        # Don't need shiny anymore (?! | source de bug avec thread ??)
        #self.shiny.kill()

    def drop_loot(self):
        for its in self.drops or self.block.get_drops(self):
            if len(its) == 3: its = (its[1],its[0],its[2])
            self.world.spawn_item(self.hitbox.center, *its)
        
    def save(self):
        # X/Y (absolute)
        x = max(0, min(self.rect.x+MS/2, MS-self.rect.w))
        y = max(0, min(self.rect.y+MS/2, MS-self.rect.h))
        
        # Build encoded character (pos, health, idx)
        c = nl_to_chars((x,MS),(y,MS),(self.hp(),L_HP),(self.idx,L_IDX))
        
        # Return C and block data
        return f"{c} {self.block.save(self.data)}"

    @staticmethod
    def load(c, *data):
        """ Load encoded data (static) """
        nl = chars_to_nums(c, MS,MS,L_HP,L_IDX)
        return *nl, data

    def draw(self, display, offset):
        # Floored (sand...) - blit in floor
        if self.block.floored:
            self.world.floor.blit(self.image, posdraw(self.world,self.rect))
        # Draw object
        else:
            super().draw(display, offset)
        # Draw shiny
        if self.shiny:
            self.shiny.draw(display, offset)

    def update(self, dt):
        super().update(dt)

        # Sapling grow
        if self.block in (blocks.OAK_SAPLING,blocks.PINE_SAPLING):
            if not self.data and randint(1, int(60/dt))==1:
                self.world.place_block(self.rect.topleft, (blocks.OAK_TREE,blocks.PINE_TREE)[self.block==blocks.PINE_SAPLING])
                self.kill()


class Shiny(Sprite):
    def __init__(self, sprite, world):
        """ The object computing shiny pixels"""
        super().__init__(world, sprite.rect.topleft, pg.Surface(sprite.rect.size), world.shiny)
        self.image.set_colorkey('black')

        # Axis
        self.axis = choice(world.upgrade_axis)
        
        # Pixels
        self.pixels = []
        self.shiny_image = world.shiny_blocks[self.axis][sprite.idx]
        
        # Shiny shader: Black and white surface
        if self.axis == 2:
            self.shiny_shader = self.shiny_image.copy()

        # Compute shiny image
        # Loop pixels
        for x in range(0, sprite.rect.w, world.pixel_size):
            for y in range(0, sprite.rect.h, world.pixel_size):
                # Check if not transparent
                if not sprite.image.get_at((x,y))[3]: continue
                #  Random
                if randint(0,SHINY_PIXELS-1): continue
                # Get the shiny pixel
                pixel = self.shiny_image.subsurface(x,y,world.pixel_size, world.pixel_size)
                # Blit in shiny image
                self.image.blit(pixel, (x,y))
                # Regster to pixels
                self.pixels.append((x,y))

                # Shiny shader: update blackwhite surface
                if self.axis == 2:
                    pg.draw.rect(self.shiny_shader, 'white', (x,y,world.pixel_size, world.pixel_size))
       
    def draw(self, display, offset):
        # Register shiny shaders
        if self.axis == 2:
            self.world.sprites.shiny_shader_surf.blit(self.shiny_shader, posdraw(self.world,self.rect))
        # Draw shiny image
        else:
            super().draw(display, offset)

