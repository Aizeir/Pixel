from pygame.math import Vector2 as vec2
from pygame.math import Vector3 as vec3
from keybinds import *

W, H = 960, 540
TILESIZE = 64
ITEM_SIZE = 64
FPS = 60
ANIM_SPEED = 4
FONT = 24

G, C, S = 1, 3, 3
GCS = [G,C,S]

CHUNK = 16
MAP_SIZE = CHUNK*128
GEN_START = 2
GEN_LOAD = 1

DAMAGE_PIXELS = 3
SHINY_PIXELS  = 8

PIX_MX = 150
PIX_MY = 600
GRAVITY = 30
PIX_TIME = 2000

INTERACT_RANGE = 256
DAMAGE_COOLDOWN = 300
PLACEMENT_INC = TILESIZE/4
MONSTER_SPAWN = 120 * FPS
MAX_MONSTERS = 6

AXIS = ("Graphics", "Color", "Shader")
SHINY_PROBA = 200

LAYERS = {
    "floor": 0,
    "main": 1,
}

UI = {
    'white' : '#fafafa',
    'light1': '#d4d8e0',
    'light2': '#acacac',
    'light3': '#918b8c',
    'gray'  : '#6b615e',
    'dark1' : '#3b342e',
    'dark2' : '#24211a',
    'dark3' : '#0e0d0a',
    'black' : '#030201',
}
COLORS = {
    'green': (142,160,145),
    'blue':  (81,82,98),
    'orange':(174,106,71),
    'yellow':(202,160,90),
    'lime':  (201,204,161),
    'gray':  (99,120,125),
    'purple':(84,51,68),
    'red':   (139,64,73),
}