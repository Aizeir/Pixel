import pygame as pg
from util.support import *
from sprites.sprite import Sprite


class Slash(Sprite):
    def __init__(self, world, char, damage, targets, anim, groups):
        self.char = char
        side = self.char.status.split('_')[0]
        super().__init__(world, self.char.rect.topleft, {None: anim[side]}, groups)
        self.targets = targets
        self.speed = 10
        self.damage_pts = damage

        # Adjust side
        match side:
            case 'left': self.rect.midright = self.char.rect.midleft+vec2(0,8)
            case 'right': self.rect.midleft = self.char.rect.midright-vec2(0,8)
            case 'up': self.rect.midbottom = self.char.rect.midtop+vec2(0,24)
            case 'down': self.rect.midtop = self.char.rect.midbottom-vec2(0,8)

    def attack(self):
        damage = 0
        for group in self.targets:
            # Blocks with certain type
            if isinstance(group, str):
                for sprite in pg.sprite.spritecollide(self, self.world.blocks, False):
                    if sprite.type != group: continue
                    
                    res = sprite.damage(self.char, self.damage_pts)
                    if res != DMG_NONE:
                        damage = self.damage_pts
            # Sprite group (entities...)
            else:
                for sprite in pg.sprite.spritecollide(self, group, False):
                    if sprite == self.char: continue
                    
                    res = sprite.damage(self.char, self.damage_pts)
                    if res != DMG_NONE:
                        damage = self.damage_pts

        return damage

    def animate(self, dt):
        if not self.animated: return
        if self.status not in self.animation: return
        
        self.frame_idx += ANIM_SPEED * self.speed * dt
        if self.frame_idx >= len(self.animation[self.status]):
            self.kill()
        else:
            self.image = self.animation[self.status][int(self.frame_idx)]
