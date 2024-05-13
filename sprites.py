import json
from math import sin
from perlin_noise import PerlinNoise
from random import choice, randint, shuffle
import pygame as pg
from settings import *
from support import *
import items

class Sprite(pg.sprite.Sprite):
    def __init__(self, world, pos, anim, groups, hitbox=None, z=LAYERS["main"], status=None, health=1, drops=()):
        super().__init__(groups)
        self.world = world
        # Animation
        self.status = status
        self.animation = anim
        self.animated = isinstance(anim, dict)
        self.frame_idx = 0 if self.animated else -1
        self.image = anim[status][0] if self.animated else anim
        
        # Rect
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = hitbox.move(self.rect.topleft) if hitbox else pg.Rect(self.rect.midleft, (self.rect.w, self.rect.h/2))
        self.z = z
        # Stats
        self.max_health = health
        self.health = health
        self.drops = drops
        self.unbreakable = False

        self.pixels_list = None
        self.pixels_num = None
        self.damages = None

    def damage(self, amount):
        if self.unbreakable: return False
        
        self.health -= amount

        # if no pixel list: generate
        if not self.pixels_list:
            self.pixels_list = self.get_pixels()
            self.pixels_num = len(self.pixels_list)

        # health
        if self.health <= 0:
            self.world.break_sprite(self)
            return True
        else:
            # compute and spawn pixels
            n = amount * self.pixels_num // self.max_health // DAMAGE_PIXELS
            pixels = self.pixels_list[:n]
            self.pixels_list = self.pixels_list[n:]
            self.world.spawn_pixels(self.rect, pixels)

            # damaged pixels
            if not self.damages:
                self.damages = pg.Surface(self.rect.size, pg.SRCALPHA, 32)
            for px in pixels:
                rect = (px[:2]-vec2(self.rect.topleft), (self.world.pixel_size, self.world.pixel_size))
                pg.draw.rect(self.damages, 'black', rect)

    def get_pixels(self):
        X,Y = self.rect.topleft
        pixels = []
        for x in range(0,self.image.get_width(),self.world.pixel_size):
            for y in range(0,self.image.get_height(),self.world.pixel_size):
                color = self.image.get_at((x,y))
                if not color[3]: continue
                pixels.append([
                    X+x,Y+y,
                    randint(-PIX_MX,PIX_MX),randint(-PIX_MY, 0),
                    Y+y,
                    color[:3],
                    pg.time.get_ticks(),
                    None])
        shuffle(pixels)
        return pixels

    def drop_loot(self):
        for item, amount in self.drops:
            self.world.spawn_item(self.hitbox.center, item, amount)

    def animate(self, dt):
        if not self.animated: return
        if self.status not in self.animation: return
        
        self.frame_idx += ANIM_SPEED * dt
        self.frame_idx %= len(self.animation[self.status])
        self.image = self.animation[self.status][int(self.frame_idx)]

    def update(self, dt):
        self.animate(dt)

class Block(Sprite):
    def __init__(self, world, block, pos, groups, health=None, data="", drops=(), unbreakable=False):
        anim = world.graphics['tilesets']['props'][block.idx]
        self.block = block
        super().__init__(world, pos, anim, groups, block.hitbox, health=health or block.health, drops=drops)

        self.idx = block.idx
        self.type = block.type
        self.unbreakable = unbreakable
        self.data = block.load(data)

        self.shiny = None
        if block.shiny and world.upgrade_axis and randint(1, SHINY_PROBA) == 1:
            self.shiny = Shiny(self, world, (world.sprites, world.shiny))
    
    def damage(self, amount):
        r = super().damage(amount)
        if r == None:
            sounds.pixel_dmg.play()
        return r
    
    def get_pixels(self):
        pixels = super().get_pixels() if self.block.pixels else []
        if self.shiny:
            X,Y = self.rect.topleft
            for px in pixels:
                color = self.shiny.image.get_at((px[0]-X,px[1]-Y))
                if color[3] and color[:3]!=(0,0,0):
                    px[-1] = self.shiny.axis
                    px[5] = color[:3]
            self.shiny.kill()
        return pixels

    def drop_loot(self):
        for item, amount in self.drops or self.block.get_drops(self):
            self.world.spawn_item(self.hitbox.center, item, amount)
        
    def save(self):
        return f"{self.rect.x} {self.rect.y} {self.health} {self.idx} {self.block.save(self.data)}"


class Entity(Sprite):
    def __init__(self, world, pos, anim, groups, hitbox, collides, z=LAYERS["main"]):
        super().__init__(world, pos, anim, groups, hitbox, z, 'right_idle')

        # Movement
        self.direction = vec2()
        self.speed = 200

        # Collision
        self.pos = vec2(self.hitbox.center)
        self.hitbox_offset = self.pos-self.rect.center
        self.collides = collides

        # Timers
        self.timers = {
            #"timer": Timer(200),
        }

    def get_status(self):
        # Idle
        if self.direction.magnitude() == 0:
            self.status = self.status.split("_")[0]+"_idle"

    def teleport(self, pos):
        self.hitbox.center = pos
        self.rect.center = self.hitbox.center - self.hitbox_offset
        self.pos = vec2(self.hitbox.center)

    def move(self, dt):
        # Normalize direction
        if self.direction.magnitude() > 0:
            self.direction = self.direction.normalize()
        
        # Apply movement
        self.hitbox.centerx += round(self.direction.x * self.speed * dt)
        collision(self, self.collides, "h")
        self.hitbox.centery += round(self.direction.y * self.speed * dt)
        collision(self, self.collides, "v")

        self.rect.center = self.hitbox.center - self.hitbox_offset
        self.pos = vec2(self.hitbox.center)
        self.direction = vec2()
        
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
        return f"{self.rect.x} {self.rect.y} {self.health}"

    def update(self, dt):
        super().update(dt)
        self.get_status()
        self.move(dt)
        self.animate(dt)
        self.update_timers()


class EntityItem(Sprite):
    def __init__(self, world, pos, item, amount, dura, image, groups):
        super().__init__(world, pos, image.copy(), groups, pg.Rect(4,4,56,56))
        self.item = item
        self.amount = amount
        self.dura = dura
        self.time = pg.time.get_ticks()

        self.setup_shadow()

    def setup_shadow(self):
        shadow_img = pg.Surface((self.rect.w/4,self.rect.h/8))
        shadow_img.fill('white')
        shadow_img.set_colorkey('white')
        pg.draw.ellipse(shadow_img, 'black', (0,0,self.rect.w/4,self.rect.h/8))
        self.shadow_surf = pg.transform.scale(shadow_img, (self.rect.w, self.rect.h/2))
        self.shadow_surf.set_alpha(150)

    def update_offset(self, offset):
        x = self.rect.x-offset.x
        y = self.rect.bottom-int(self.rect.height/3.2)-offset.y
        self.level.display.blit(self.shadow_surf, (x, y))

    def update(self, dt):
        x = 1 + (self.amount-1)**0.5
        self.image.set_alpha(min(256, abs(sin((pg.time.get_ticks()*x-self.time)/512))*512))


class Shiny(Sprite):
    def __init__(self, sprite, world, groups):
        r = sprite.rect
        image = pg.Surface(r.size)
        super().__init__(world, r.topleft, image, groups)
        self.image.set_colorkey('black')
        
        # Axis
        self.axis = choice(world.upgrade_axis)
        self.pixels = []
        shiny_image = world.shiny_blocks[self.axis][sprite.idx]

        # Image
        colors = []
        for x in range(0, r.w, world.pixel_size):
            for y in range(0, r.h, world.pixel_size):
                opaque = self.image.get_at((x,y))[3]
                if not opaque: continue
                if randint(0,SHINY_PIXELS): continue
                pixel = shiny_image.subsurface(x,y,world.pixel_size, world.pixel_size)
                self.image.blit(pixel, (x,y))
                self.pixels.append((x,y))
                colors.append(pixel.get_at((world.pixel_size//2,world.pixel_size//2))[:3])
                
        self.color = max(set(colors), key=colors.count)

class Pixels(pg.sprite.Sprite):
    def __init__(self, rect, pixels, size, groups):
        super().__init__(groups)
        self.size = size
        self.pixels = pixels
        self.rect = rect
        self.hitbox = self.rect
        self.z = LAYERS['main']

    def collect(self, plr, px):
        if px[6] != 0:
            px[2] = plr.rect.x-px[0]
            px[3] = -PIX_MY
            px[4] = plr.rect.y
            px[6] = 0
            if px[7]==None:
                plr.pixels += 1
            else:
                plr.shiny_pixels[px[7]] += 1

    def draw(self, display, offset):
        for x,y,_,_,_,color,_,_ in self.pixels:
            pg.draw.rect(display, color, (x-offset.x,y-offset.y,self.size,self.size))

    def update(self, dt):
        time = pg.time.get_ticks()
        to_delete = []

        for i, px in enumerate(self.pixels):
            # Move pixels
            px[0] += px[2]*dt
            px[1] += px[3]*dt
            PIX_MY
            # Gravity
            px[3] += GRAVITY
            # Rebond
            if px[1] >= px[4] and px[3] >= 0:
                px[3] = -PIX_MX *FPS*dt
                px[2] /= 2      *FPS*dt
                # Timer
                if time - px[6] >= PIX_TIME:
                    to_delete.append(i)
        
        # Remove pixels
        self.pixels = [px for i,px in enumerate(self.pixels) if i not in to_delete]
        if not self.pixels: self.kill()