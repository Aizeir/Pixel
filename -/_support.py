import json
from threading import Thread
import pygame as pg, os, time, sys
from util.keybinds import *
from util.settings import *
from util.timer import Timer
from util.sounds import sound_dict
import moderngl, util.sounds as sounds
pg.init()


# ONEFILE
def res(relpath):
    dir = getattr(sys, '_MEIPASS',
        os.path.dirname(os.path.abspath(__file__)))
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

def import_tileset(path, color, tilew=TILESIZE, tileh=TILESIZE,scale=1):
    if isinstance(path, str): image = load("assets/"+path+".png")
    else: image = path
    if scale!=1: image = scaleimg(image, scale)

    tilemap = []
    for y in range(image.get_height()//tileh):
        tilemap.append(image.subsurface((color*tilew, y*tileh, tilew, tileh)))
    return tilemap

def scaleimg(img, x):
    return pg.transform.scale(img, vec2(img.get_size())*x)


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


