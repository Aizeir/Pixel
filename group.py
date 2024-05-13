import pygame as pg
from sprites import *
from util.support import *
import items

class CameraGroup(pg.sprite.Group):
    def __init__(self, world):
        super().__init__()
        self.world = world
        self.display = self.world.display
        self.offset = vec2()
        self.lights = []
        self.shades = []
        self.shades_imgs = []
        self.shades_x = []
        self.shade_img = pg.Surface((1,1))
        self.shiny_shader_surf = self.display.copy()

    def compute_offset(self):
        player = self.world.player
        self.offset.x = player.rect.centerx - W/2
        self.offset.y = player.rect.centery - H/2

    def compute_shadow(self, s):
        if s == 3 and self.shades:
            self.shade_img = pg.Surface((max(self.shades_x)+2*TILESIZE, 2*TILESIZE))
            x=0
            for img in self.shades_imgs:
                self.shade_img.blit(img, (x,0))
                x += img.get_width()
        else:
            self.shade_img = pg.Surface((1,1))

    def draw(self):
        player = self.world.player
        self.shiny_shader_surf.fill('black')

        for sprite in sorted(self.sprites(), key=lambda s: s.hitbox.bottom):
            if sprite == player and sprite.dead: continue

            sprite.draw(self.display, self.offset)

            # Debug rect/hitbox
            #pg.draw.rect(self.display,'red',offset_rect,5)
            #hitbox_rect = sprite.hitbox.move(-self.offset)
            #pg.draw.rect(self.display,'green',hitbox_rect,5)

    def update(self, dt):
        player = self.world.player
        s = self.world.stage[2]
        self.lights.clear()
        self.shades.clear()
        self.shades_imgs.clear()
        self.shades_x.clear()
        shades_imgs_x = [0]

        for sprite in filter(lambda sprite: player.pos.distance_to(sprite.hitbox.center) <= 2*GEN_LOAD*CHUNK*TILESIZE, self.sprites()):
            sprite.update(dt)
            
            # Shaders
            if not sprite.rect.move(-self.offset).colliderect((0,0,W,H)): continue
            pos = sprite.rect.center

            if s >= 1:
                INTEN = .2
                RANGE = 3*TILESIZE
                if sprite==player:
                    intensity = INTEN + 1*(player.inventory.item()==items.TORCH)
                    self.lights.append((*pos, intensity, RANGE))
                elif isinstance(sprite, Monster):
                    self.lights.append((*pos, INTEN, RANGE))
                    
            if s >= 2:
                if isinstance(sprite, Block) and sprite.shiny:
                    x = len(sprite.shiny.pixels)
                    self.lights.append((*pos, INTEN+x/(2*(x+5)), RANGE//3*2))
                if self.world.interacts in sprite.groups():
                    self.lights.append((*pos, INTEN, RANGE//3*2))
                elif isinstance(sprite, EntityItem):
                    self.lights.append((*pos, INTEN, RANGE//3))
                    
            if s == 3:
                if (isinstance(sprite, Block) and not sprite.block.shadow) or isinstance(sprite, Entity):
                    if sprite.image not in self.shades_imgs:
                        self.shades_imgs.append(sprite.image)
                        shades_imgs_x.append(shades_imgs_x[-1]+sprite.rect.w)
                    self.shades_x.append(shades_imgs_x[self.shades_imgs.index(sprite.image)])
                    self.shades.append([*sprite.rect])
         
        self.compute_shadow(s)