import pygame as pg, os, time
from keybinds import *
from settings import *
from timer import Timer
from sounds import sound_dict
import sounds
import moderngl
pg.init()

# Debug
debug_font = pg.font.Font(None,30)
def debug(info, y=10, x=10, surf=None):
    surf = surf or pg.display.get_surface()
    debug_surf = debug_font.render(str(info),True,'White')
    debug_rect = debug_surf.get_rect(topleft = (x,y))
    pg.draw.rect(surf, 'Black', debug_rect)
    surf.blit(debug_surf, debug_rect)
def print_time(func, *a, **k):
    t1 = time.time()
    r = func(*a, **k)
    t2 = time.time()
    #print(f"Fonction {func.__name__}: {round((t2-t1)*1000)} ms")
    return r

# Placement
def placement_pos(vec):
    return ((vec.x-TILESIZE/2)//PLACEMENT_INC)*PLACEMENT_INC+TILESIZE/2, ((vec.y-TILESIZE/2)//PLACEMENT_INC)*PLACEMENT_INC+TILESIZE/2

# Image
def load(path):
    return pg.image.load(path).convert_alpha()

def flip_frames(frames, x, y):
    return tuple(pg.transform.flip(i,x,y) for i in frames)

def import_folder(path):
    images = []

    for _, _, files in os.walk(path):
        for filename in files:
            image_path = path + "/" + filename
            image = pg.image.load(image_path).convert_alpha()
            images.append(image)

    if not images: raise FileNotFoundError("Chemin invalide: "+path)
    return images

def import_folder_dict(path):
    image_dict = {}

    for _, _, files in os.walk(path):
        for filename in files:
            image_path = path + "/" + filename
            image = pg.image.load(image_path).convert_alpha()
            image_dict[filename.split(".")[0]] = image

    return image_dict
def import_image(path, tilew, tileh):
    if isinstance(path, str): image = pg.image.load("assets/"+path+".png").convert_alpha()
    else: image = path

    tilemap = []
    for y in range(image.get_height()//tileh):
        for x in range(image.get_width()//tilew):
            tilemap.append(image.subsurface((x*tilew, y*tileh, tilew, tileh)))
    return tilemap

def import_tileset(path, color, tilew=TILESIZE, tileh=TILESIZE):
    if isinstance(path, str): image = pg.image.load("assets/tilesets/"+path+".png").convert_alpha()
    else: image = path

    tilemap = []
    for y in range(image.get_height()//tileh):
        tilemap.append(image.subsurface((color*tilew, y*tileh, tilew, tileh)))
    return tilemap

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
    with open(f"assets/shaders/{name}", 'r') as file:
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