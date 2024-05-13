from util.support import *
from sprites.sprite import Sprite


class Entity(Sprite):
    def __init__(self, world, pos, anim, groups, hitbox, health=None):
        super().__init__(world, pos, anim, groups, hitbox, 'right_idle', health)

        # Movement
        self.direction = vec2()
        self.speed = 200

        # Collision
        self.pos = vec2(self.hitbox.center)
        self.hitbox_offset = self.pos-self.rect.center

        # Timers
        self.timers = {
            #"timer": Timer(200),
        }

    def get_status(self):
        """ Compute entity status. """
        # Idle
        if self.direction.magnitude() == 0:
            self.status = self.status.split("_")[0]+"_idle"

    def set_position(self, pos=None):
        """ Set position (regardless collisions). """
        self.hitbox.center = pos or self.hitbox.center
        self.rect.center = self.hitbox.center - self.hitbox_offset
        self.pos = vec2(self.hitbox.center)

    def move(self, dt):
        # Normalize direction
        if self.direction.magnitude() > 0:
            self.direction = self.direction.normalize()
        
        # Apply movement
        self.hitbox.centerx += round(self.direction.x * self.speed * dt)
        self.collides("h")
        self.hitbox.centery += round(self.direction.y * self.speed * dt)
        self.collides("v")

        self.set_position()
        
    def collides(self, dir):
        """ Collisions in specific diretion """
        for sprite in self.world.collides.sprites():
            if sprite != self and sprite.hitbox.colliderect(self.hitbox):
                if dir == "h":
                    if self.direction.x > 0:
                        self.hitbox.right = sprite.hitbox.left
                    elif self.direction.x < 0:
                        self.hitbox.left = sprite.hitbox.right
                elif dir == "v":
                    if self.direction.y > 0:
                        self.hitbox.bottom = sprite.hitbox.top
                    elif self.direction.y < 0:
                        self.hitbox.top = sprite.hitbox.bottom

    def animate(self, dt):
        super().animate(dt)
        self.rect = self.image.get_rect(center=self.pos-self.hitbox_offset)

    def update_timers(self):
        for timer in self.timers.values():
            timer.update()
    def reset_timers(self):
        for timer in self.timers.values():
            timer.deactivate()

    def save(self):
        return f"{self.rect.x} {self.rect.y} {self.hp()}"

    def update(self, dt):
        super().update(dt)
        self.get_status()
        self.move(dt)
        self.update_timers()
