import pygame as pg, os, time, sys
import json
import moderngl
from threading import Thread
from random import randint, shuffle

import util.sounds as sounds
from util.keybinds import *
from util.settings import *
from util.colors import *
from util.timer import Timer
from util.sounds import sound_dict
pg.init()


# ONEFILE
def res(relpath):
    dir = getattr(sys, '_MEIPASS',
        os.path.dirname(os.path.abspath(__file__)).replace('util','')
    )
    return os.path.join(dir, relpath)


# Debug
debug_font = pg.font.Font(None,30)
def debug(info, y=16, x=16, surf=None, font=debug_font):
    surf = surf or pg.display.get_surface()
    debug_surf = font.render(str(info),True,UI['dark1'])
    debug_rect = debug_surf.get_rect(topleft = (x,y))
    pg.draw.rect(surf, UI['light2'], debug_rect.inflate(4, -6))
    surf.blit(debug_surf, debug_rect)

def print_time(func, *a, **k):
    t1 = time.time()
    r = func(*a, **k)
    t2 = time.time()
    #print(f"Fonction {func.__name__}: {round((t2-t1)*1000)} ms")
    return r


# Font
def font(path, size=FONT):
    return pg.font.Font(res("assets/ui/"+path), size)


# Image
def rectdraw(w,r):
    return pg.Rect(posdraw(w,r.topleft),r.size)

def posdraw(w,r):
    return (vec2(r[:2])-w.sprites.offset)#/w.scale

def load(path):
    return pg.image.load(res(path)).convert_alpha()

def flip_frames(frames, x, y):
    return tuple(pg.transform.flip(i,x,y) for i in frames)

def import_folder(path):
    images = []

    for _, _, files in os.walk(path):
        for filename in files:
            image_path = path + "/" + filename
            image = load(image_path).convert_alpha()
            images.append(image)

    if not images: raise FileNotFoundError("Chemin invalide: "+path)
    return images

def import_folder_dict(path):
    image_dict = {}

    for _, _, files in os.walk(path):
        for filename in files:
            image_path = path + "/" + filename
            image = load(image_path).convert_alpha()
            image_dict[filename.split(".")[0]] = image

    return image_dict

def import_image(path, tilew, tileh):
    if isinstance(path, str): image = load("assets/"+path+".png")
    else: image = path

    tilemap = []
    for y in range(image.get_height()//tileh):
        for x in range(image.get_width()//tilew):
            tilemap.append(image.subsurface((x*tilew, y*tileh, tilew, tileh)))
    return tilemap

def import_tileset(path, size=TILEINT):
    image = load("assets/"+path+".png") if isinstance(path, str) else path
    tilemap = []
    for y in range(image.get_height()//size[0]):
        for x in range(image.get_width()//size[1]):
            tilemap.append(image.subsurface((x*size[0], y*size[1], size[0], size[1])))
    return tilemap

def scaleimg(img, x):
    return pg.transform.scale(img, vec2(img.get_size())*x) if x!=1 else img

def load_color(img,c,scale=1):
    for y in range(img.get_height()):
        for x in range(img.get_width()):
            color = img.get_at((x,y))
            if color[3]:
                img.set_at((x,y), (*MATCH_COLORS[c].get(color[:3], color[:3]), color[3]))
    return scaleimg(img,scale)

# Placement
def placement_pos(pos,center,offset):
    return (pos-center)//(TILESIZE/4)*TILESIZE//4-offset

# Hitbox
def hitbox_8(hb):
    return pg.Rect(tuple(x*8 for x in hb))
def collision(self, collides, direction):
    for sprite in collides.sprites():
        if sprite != self and sprite.hitbox.colliderect(self.hitbox):
            if direction == "h":
                if self.direction.x > 0:
                    self.hitbox.right = sprite.hitbox.left
                elif self.direction.x < 0:
                    self.hitbox.left = sprite.hitbox.right
            elif direction == "v":
                if self.direction.y > 0:
                    self.hitbox.bottom = sprite.hitbox.top
                elif self.direction.y < 0:
                    self.hitbox.top = sprite.hitbox.bottom

# Pixels
def get_pixels(world, image):
    """ Return image pixels. """
    pixels = []
    for x in range(0,image.get_width(),world.pixel_size):
        for y in range(0,image.get_height(),world.pixel_size):
            color = image.get_at((x,y))
            if not color[3]: continue
            pixels.append([
                # Position [0:1]
                x,y,
                # Velocity [2:3]
                randint(-PIX_MX,PIX_MX),randint(-PIX_MY, 0),
                # Color [4]
                color[:3],
                # Type [5] (None=NORMAL, 0=G,1=C,2=S, -1=TAKEN)
                None,
                # Collected [6]
                False])
    shuffle(pixels)
    return pixels[:len(pixels)*2//3]

# Shaders
def load_shader(name):
    with open(res(f"assets/shaders/{name}"), 'r') as file:
        return file.read()

def texture(ctx, surf):
    tex = ctx.texture(surf.get_size(), 4)
    tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
    tex.swizzle = 'BGRA'
    tex.write(surf.get_view('1'))
    return tex

def render(tex, render, **uniforms):
    if isinstance(tex, pg.Surface):
        tex = texture(render.ctx, tex)

    textures = [tex]
    tex.use(0)

    for uniform, value in uniforms.items():
        if isinstance(value, pg.Surface):
            value = texture(render.ctx, value)
        if isinstance(value, moderngl.Texture):
            value.use(len(textures))
            render.program[uniform] = len(textures)
            textures.append(value)
        else:
            try:
                render.program[uniform] = value
            except: pass
    render.render(mode=moderngl.TRIANGLE_STRIP)

    for i, t in enumerate(textures):
        t.release()


# Text
def textr(text, font, color, **k):
    t = font.render(text, False, color)
    return t, t.get_rect(**k)

# Overlay
def draw_item(surface, font, icon, amount, pos):
    rect = icon.get_rect(topleft=pos)
    surface.blit(icon, rect)
    surface.blit(*textr(str(amount),font,UI['dark1'],
        center=rect.midbottom))

# Input
def iskeys(keys, K):
    return any([keys[k] for k in K])


# Thread
def thread(func):
    def inner(*a,daemon=True,**k):
        th = Thread(target=func, args=a, kwargs=k, daemon=daemon)
        th.start()
        return th
    return inner


# Biome data
def get_biome_data():
    with open(res("assets/biome.json"), "r") as file:
        return json.load(file)
    
# Encoding
def num_to_chars(n):
    c=""
    while n>=MAXCHR:
        n, c = n//MAXCHR,c+chr(n%MAXCHR)
    c += chr(n)
    return c

def chars_to_num(c):
    return sum([ord(x)*MAXCHR**i for i,x in enumerate(c)])

def nl_to_num(*nl):
    """ 
    Trier par taille de limite
    > (n1*l2+n2)*l3+n3
    > L = l1*l2*l3
    """
    n = nl[0][0]
    for ni, li in nl[1:]:
        n = n*li+ni
    return int(n)

def num_to_nl(n, *l):
    """ Meme tri que nl_to_num """
    ni = []
    for li in reversed(l):
        ni.insert(0, n%li)
        n //= li
    return ni

def nl_to_chars(*nl):    return num_to_chars(nl_to_num(*nl) )
def chars_to_nums(c,*l): return num_to_nl(chars_to_num(c),*l)
def nl_pos(x,y):         return x-MS/2,y-MS/2


# iSOMETRIC
iso_vecx = vec2(1, 0.5)
iso_vecy = vec2(-1, 0.5)
iso_vecz = vec2(0,-1)
def to_isometric(pos, z=0, off=pg.math.Vector3()):
    return pos[0]*iso_vecx + pos[1]*iso_vecy + (z-off.z)*TILESIZE*iso_vecz - off.xy

norm_vecx = vec2(0.5, -0.5)
norm_vecy = vec2(1, 1)
norm_vecz = vec2(0, -1)
def to_normal(x,y, off=(0,0,0)):
    x += off[0]
    y += off[1]-off[2]*TILESIZE
    return x*norm_vecx + y*norm_vecy