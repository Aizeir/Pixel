import pygame as pg
pg.init()

COLORS = {
    (142,160,145):"green",
    (81,82,98):"blue",
    (174,106,71):"orange",
    (202,160,90):"yellow",
    (201,204,161):"lime",
    (99,120,125):"gray",  
    (84,51,68):"purple",
    (139,64,73):"red",
}

image = pg.image.load("assets/tilesets/r0/Items.png")
image = pg.transform.scale(image, (image.get_width()/8,image.get_height()/8))

crafts = []
for i in range(image.get_height()//8):
    img = image.subsurface((0, i*8, 8, 8))
    ls = []
    for y in range(8):
        r = []
        for x in range(8):
            color = img.get_at((x,y))
            if color[3]:
                r.append(COLORS.get(color[:3],1))
            else :
                r.append(0)
        ls.append(r)
    crafts.append(ls)