import pygame as pg
from settings import *
from sprites import Sprite


class Slash(Sprite):
    def __init__(self, world, damage, targets, anim, groups):
        self.player = world.player
        side = self.player.status.split('_')[0]
        super().__init__(world, self.player.rect.topleft, {None: anim[side]}, groups)
        self.targets = targets
        self.speed = 10
        self.damage_pts = damage

        # Adjust side
        match side:
            case 'left': self.rect.midright = self.player.rect.midleft+vec2(0,8)
            case 'right': self.rect.midleft = self.player.rect.midright-vec2(0,8)
            case 'up': self.rect.midbottom = self.player.rect.midtop+vec2(0,24)
            case 'down': self.rect.midtop = self.player.rect.midbottom-vec2(0,8)

    def attack(self):
        damage = 0
        for group in self.targets:
            if isinstance(group, str):
                for sprite in pg.sprite.spritecollide(self, self.world.blocks, False):
                    if sprite.type == group:
                        sprite.damage(self.damage_pts)
                        damage = self.damage_pts
            else:
                for sprite in pg.sprite.spritecollide(self, group, False):
                    sprite.damage(self.damage_pts)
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
