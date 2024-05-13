from pygame.math import Vector2 as vec2
from pygame.math import Vector3 as vec3
from util.keybinds import *

# General
W, H = 960, 540
TILESIZE = 64
TILE = vec2(TILESIZE,TILESIZE)
TILEINT = (TILESIZE,TILESIZE)
TS_2 = TILESIZE**2
FPS = 60
ANIM_SPEED = 6
FONT = 16

# GCS
G, C, S = 1, 3, 3
GCS = [G,C,S]
AXIS = ("Graphics", "Color", "Shader")

# Map
CHUNK = 16
MAPSIZE = CHUNK*8 * 2
MS = MAPSIZE*TILESIZE

# Generation
SPAWN_RAD = 1*CHUNK
GEN_START = 2
GEN_LOAD = 1
WILD_CHEST = 1000
DETAIL_PROBA = 20
DETAIL_ROTATE = [0,0,1,1,1,1]

# Biomes
DESERT = "desert"
SAVANA = "savana"
PLAINS = "plains"
FOREST = "forest"
TAIIGA = "taiiga"
TUNDRA = "tundra"
BIOMES = [DESERT,SAVANA,PLAINS,FOREST,TAIIGA,TUNDRA]

# EntityItem and Item size
ITEM_SIZE = 64

# pixels in blocks (trees...)
DAMAGE_PIXELS = 3
SHINY_PIXELS  = 1
SHINY_PROBA = 1000

# Entity pixels
PIX_MX = 150
PIX_MY = 600
GRAVITY = 30
PIX_TIME = 2000

# DAMAGE
DMG_NONE = 0
DMG_HURT = 1
DMG_DEAD = 2

# Items
CHESTSIZE = 8
SLASH_COOLDOWN = 500

# Monsters
DAMAGE_COOLDOWN = 300
COMBAT_COOLDOWN = 30 * FPS
MONSTER_SPAWN = 30 * FPS
MAX_MONSTERS = 20

# Pixit
MAX_SLIMEBALLS = 8

# Slimeball
SLIMEBALL_RANGE = TILESIZE*4
SLIMEBALL_SPEED = 400
SLIME_DAMAGE = 1

# Placement
PLACEMENT_INC = TILESIZE/4

# useless
LAYERS = {
    "floor": 0,
    "main": 1,
}

# Colors
UI = {
    'white' : (250, 250, 250),
    'light1': (212, 216, 224),
    'light2': (172, 172, 172),
    'light3': (145, 139, 140),
    'gray'  : (107, 97, 94),
    'dark1' : (59, 52, 46),
    'dark2' : (36, 33, 26),
    'dark3' : (14, 13, 10),
    'black' : (3, 2, 1),
}

COLORS = {
    'lime':  (201,204,161),
    'yellow':(202,160,90),
    'orange':(174,106,71),
    'red':   (139,64,73),
    'purple':(84,51,68),
    'blue':  (81,82,98),
    'gray':  (99,120,125),
    'green': (142,160,145),
}
ALL_COLORS = [
    list(COLORS.values()),
    [(122, 204, 204), (98, 125, 179), (85, 64, 128), (89, 40, 88), (128, 64, 85), (179, 125, 98), (204, 201, 122), (112, 179, 98), (64, 128, 106), (39, 68, 87), (204, 204, 204), (153, 148, 145), (102, 92, 95), (51, 43, 51), (128, 78, 70), (77, 42, 42)],
    [(132, 120, 117), (97, 92, 80), (75, 90, 87), (154, 155, 167), (136, 131, 152), (108, 89, 92), (105, 67, 67), (147, 78, 72), (184, 99, 67), (171, 155, 142), (188, 133, 99), (170, 143, 104), (198, 164, 130), (141, 121, 78), (210, 201, 165), (175, 179, 129), (138, 153, 109), (102, 132, 95), (81, 108, 94), (113, 98, 125), (91, 69, 95), (73, 52, 61), (81, 62, 69), (182, 92, 95)],
    [(237, 228, 218), (191, 184, 180), (145, 141, 141), (99, 97, 103), (53, 53, 64), (169, 73, 73), (202, 89, 84), (229, 111, 75), (227, 147, 71), (238, 181, 81), (232, 198, 91), (189, 163, 81), (139, 145, 80), (85, 125, 85), (68, 99, 80), (62, 85, 76), (139, 176, 173), (118, 159, 166), (102, 141, 169), (92, 105, 159), (90, 88, 136), (124, 109, 162), (148, 122, 157), (188, 135, 165), (217, 166, 166), (212, 194, 182), (189, 170, 151), (134, 115, 91), (126, 103, 76), (115, 91, 66),(96, 75, 61),(77, 63, 56)]
]

#"""
MATCH_COLORS = [
    {ALL_COLORS[-1][i]: ALL_COLORS[0][idx]
        for i,idx in enumerate((0,7,6,5,4, 4,3,2,2,1, 1,0,7,6,5, 5,6,6,6,5, 4,5,5,5,5, 0,0,2,2,3, 3,4))
    }
]
MATCH_COLORS.extend([
    {color: min(colors,
        key=lambda c: sum((a - b) ** 2 for a, b in zip(color, c))
    ) for color in ALL_COLORS[-1]
    } for colors in ALL_COLORS[1:]
])
"""
MATCH_COLORS = [
    {color: color for color in ALL_COLORS[-1]} for _ in ALL_COLORS
]
"""

# Music
MUSIC_END = pg.USEREVENT+1

# ENCODING
MAXCHR = 1114112
L_HP = 1000
L_IDX = 100

# Dialog
TYPE_TIME = 80