import pygame as pg, math

from util.support import *
from panel.panel import Panel

UPGRADE_PANEL = Panel("Laptop")

SW, SH = 256,256
SYS_UNIT = 32

class Node:
    def __init__(self, coordinates):
        self.x = coordinates[0]
        self.y = coordinates[1]
        self.z = coordinates[2]
        self.pos = coordinates
    def XY(self): return self.x*SYS_UNIT, self.y*SYS_UNIT
    def intXY(self): return int(self.x*SYS_UNIT), int(self.y*SYS_UNIT)
    
class Edge:
    def __init__(self, start, stop):
        self.start = start
        self.stop  = stop

class Wireframe:
    def __init__(self):
        self.nodes = []
        self.edges = []
        self.faces = []
        self.nodes_pos = {}

    def addNodes(self, nodeList):
        for node in nodeList:
            n = Node(node)
            self.nodes.append(n)
            self.nodes_pos[tuple(node)] = n

    def addEdges(self, edgeList):
        for (start, stop) in edgeList:
            self.edges.append(Edge(self.nodes[start], self.nodes[stop]))

    def addFaces(self, faceList):
        """ addFaces(faceList -> ((n1, n2...), (n1, n2...)) ) """
        for face in faceList:
            self.faces.append(tuple(self.nodes[i] for i in face))

    def translate(self, axis, delta):
        if axis in ['x', 'y', 'z']:
            for node in self.nodes:
                setattr(node, axis, getattr(node, axis) + delta/SYS_UNIT)

    def findCentre(self):
        num_nodes = len(self.nodes)
        moyX = sum([node.x for node in self.nodes]) / num_nodes
        moyY = sum([node.y for node in self.nodes]) / num_nodes
        moyZ = sum([node.z for node in self.nodes]) / num_nodes
        return (moyX, moyY, moyZ)

    def rotateX(self, center, radians):
        for node in self.nodes:
            y      = node.y - center[1]
            z      = node.z - center[2]
            d      = math.hypot(y, z)
            theta  = math.atan2(y, z) + radians
            node.z = center[2] + d * math.cos(theta)
            node.y = center[1] + d * math.sin(theta)

    def rotateY(self, center, radians):
        for node in self.nodes:
            x      = node.x - center[0]
            z      = node.z - center[2]
            d      = math.hypot(x, z)
            theta  = math.atan2(x, z) + radians
            node.z = center[2] + d * math.cos(theta)
            node.x = center[0] + d * math.sin(theta)

    def rotateZ(self, center, radians):
        for node in self.nodes:
            x      = node.x - center[0]
            y      = node.y - center[1]
            d      = math.hypot(y, x)
            theta  = math.atan2(y, x) + radians
            node.x = center[0] + d * math.cos(theta)
            node.y = center[1] + d * math.sin(theta)

    def outputNodes(self):
        print("--- Nodes --- ")
        for i, node in enumerate(self.nodes):
            print(f"{i}: ({node.x}, {node.y}, {node.z})")

    def outputEdges(self):
        print("\n --- Edges --- ")
        for i, edge in enumerate(self.edges):
            print(f"{i}: {(edge.start.x, edge.start.y, edge.start.z)} - {(edge.stop.x, edge.stop.y, edge.stop.z)}")

rotate_speed = 40
node_rad = 4
unlo_rad = 6
root_rad = 6
unlo_w = 3
background = UI['black']
faceColor = UI['light2']
gridColor = UI['light1']
nodeColor = UI['white']
unlockColor = UI['light3']
tounlockColor = UI['gray']


@UPGRADE_PANEL.on_load
def load(self):
    self.font = self.overlay.font
    self.fontsmall = self.overlay.world.game.fontsmall
    self.letters = {
        (G+.5,0,0): self.font.render(AXIS[0][0], False, nodeColor),
        (0,C+.5,0): self.font.render(AXIS[1][0], False, nodeColor),
        (0,0,S+.5): self.font.render(AXIS[2][0], False, nodeColor)
    }

    self.wireframe = Wireframe()
    self.wireframe.addNodes([(0,0,0)])
    self.wireframe.addNodes([(G,0,0),(0,C,0),(0,0,S)])
    self.wireframe.addEdges([(0,n) for n in (1,2,3)])
    self.wireframe.addNodes(self.letters.keys())
    
    # Stages unlocked
    self.unlocked = Wireframe()
    self.unlocked.addNodes([self.world.stages[0]])
    for pos in self.world.stages[1:]:
        self.unlocked.addNodes([pos])
        self.unlocked.addEdges([(-2,-1)])

    # Data
    self.data = []
    px_mult = 4**self.world.stage[0]
    for i,axis in enumerate(AXIS):
        is_max = self.world.stage[i]==GCS[i]
        lvl = self.world.stage[i]
        self.data.append((i, axis, is_max,
            # Shiny cost
            (50 + 10*lvl)*px_mult if i!=0 else 125*px_mult, 
            # Pixel cost
            (1000*(lvl+1))*px_mult  
        ))
    
    # To unlock wireframe
    self.to_unlock = Wireframe()
    g,c,s = self.world.stage
    self.to_unlock.addNodes([self.world.stage])
    self.to_unlock.addNodes([(g+1,c,s)])
    self.to_unlock.addNodes([(g,c+1,s)])
    self.to_unlock.addNodes([(g,c,s+1)])
    self.to_unlock.addEdges([(0,i) for i in range(1,len(self.to_unlock.nodes)) if not self.data[i-1][2]])

    self.node_select = None
    self.node_hover = None

    # Translate all frames
    translate(self, 'x', SW/2)
    translate(self, 'y', SH/2)

    # Coos text
    self.coos_text = self.font.render(" ".join(str(self.world.stage[i]+1)+AXIS[i][0] for i in range(3)), False, nodeColor)
    self.coos_rect = self.coos_text.get_rect(midtop=(SW/2,8))

    # Upgrade button
    self.can_upgrade = False
    self.upgrade_text = self.font.render("UPGRADE", False, UI['gray'])
    self.upgrade_rect = self.upgrade_text.get_rect(midtop=self.rect.midbottom+vec2(0,4))
    self.upgrade_bg = self.upgrade_rect.inflate(8,8)
    self.rects.append(self.upgrade_bg)

    # Mouse motion
    self.rotation = {}
    self.dragging = False
    self.last_pos = self.mouse_pos.copy()


@UPGRADE_PANEL.on_input
def input(self, k, m, dt):
    self.dragging = m[0]


@UPGRADE_PANEL.on_event
def event(self, e):
    if e.type == pg.MOUSEBUTTONDOWN and e.button==1:
        if self.upgrade_rect.collidepoint(self.mouse_pos):
            # Upgrade
            if self.node_select and self.can_upgrade:
                i, axis, is_max, cost_s, cost = self.data[self.node_select-1]
                self.player.shiny_pixels[i] -= cost_s
                self.player.pixels -= cost
                self.world.upgrade(i)

                if self.world.stage == (G,C,S):
                    self.block.data = "e"
        else:
            # Node select
            self.node_select = self.node_hover

    elif e.type == pg.MOUSEMOTION and self.dragging:
        vec = (self.mouse_pos-self.last_pos)/rotate_speed
        rotate(self, 'Y', vec.x)
        rotate(self, 'X', vec.y)
        self.last_pos = self.mouse_pos.copy()


def translate(self, axis, n):
    self.wireframe.translate(axis, n)
    self.unlocked.translate(axis, n)
    self.to_unlock.translate(axis, n)

def rotate(self, axis, theta):
    self.rotation[axis] = self.rotation.get(axis,0)+theta
    rotate_func = 'rotate' + axis.upper()
    centre = (SW/2/SYS_UNIT,SH/2/SYS_UNIT,0)
    getattr(self.wireframe, rotate_func)(centre, theta)
    getattr(self.unlocked, rotate_func)(centre, theta)
    getattr(self.to_unlock, rotate_func)(centre, theta)


@UPGRADE_PANEL.on_draw
def draw(self):
    self.surface.fill(background)
    self.node_hover = None
    self.can_upgrade = False

    # GRID
    for face in self.wireframe.faces:
        pg.draw.polygon(self.surface, faceColor, list(node.XY() for node in face))
    for edge in self.wireframe.edges:
        pg.draw.line(self.surface, gridColor, edge.start.XY(), edge.stop.XY(), 1)
    for node in self.wireframe.nodes:
        pos = node.intXY()
        if node.pos in self.letters.keys():
            # Letter
            letter = self.letters[node.pos]
            self.surface.blit(letter, letter.get_rect(center=pos))
        else:
            # Point
            rad = root_rad if node == self.wireframe.nodes[0] else node_rad
            pg.draw.circle(self.surface, nodeColor, pos, rad)

    # UNLOCKED
    for edge in self.unlocked.edges:
        pg.draw.line(self.surface, unlockColor, edge.start.XY(), edge.stop.XY(), unlo_w)
    for node in self.unlocked.nodes[1:]:
        pg.draw.circle(self.surface, unlockColor, node.intXY(), unlo_rad, 0)
        if node == self.unlocked.nodes[-1]:
            pg.draw.circle(self.surface, nodeColor, node.intXY(), rad-1, 0)
    
    # TO UNLOCK
    for edge in self.to_unlock.edges:
        pg.draw.line(self.surface, tounlockColor, edge.start.XY(), edge.stop.XY(), unlo_w)
    for i, node in enumerate(self.to_unlock.nodes[1:]):
        if self.data[i][2]: continue # Max

        pos = node.intXY()
        pg.draw.circle(self.surface, tounlockColor, pos, unlo_rad, 0)
        # hover
        if (vec2(self.rect.topleft)+pos).distance_to(self.mouse_pos) < rad:
            if not self.node_hover or self.to_unlock.nodes[self.node_hover].z < node.z:
                self.node_hover = i+1

    # Hover mark
    if self.node_hover and self.node_hover!=self.node_select:
        node = self.to_unlock.nodes[self.node_hover]
        pg.draw.circle(self.surface, nodeColor, node.intXY(), rad*2, 2)

    # Selected
    space = 8
    if self.node_select:
        # Select mark
        node = self.to_unlock.nodes[self.node_select]
        pg.draw.circle(self.surface, nodeColor, node.intXY(), rad*2, 4)

        # Can upgrade
        i, axis, is_max, cost_s, cost = self.data[self.node_select-1]
        if self.player.shiny_pixels[i]>=cost_s and self.player.pixels>=cost:
            self.can_upgrade = True

        # Buttons
        i = self.node_select-1
        axis_t = self.font.render(f"{axis} {self.world.stage[i]+1} > {self.world.stage[i]+2}", False, nodeColor)
        cost_t = self.fontsmall.render(f"{self.player.shiny_pixels[i]}/{cost_s} PX-{axis[0]}", False, nodeColor)
        last_t = self.fontsmall.render(f"{self.player.pixels}/{cost} PX", False, nodeColor)
        axis_r = axis_t.get_rect(midtop=(SW/2, SH*.7))
        cost_r = cost_t.get_rect(midtop=axis_r.midbottom+vec2(0,space))
        last_r = last_t.get_rect(midtop=cost_r.midbottom+vec2(0,space))
        
        w = max(axis_r.w,cost_r.w,last_r.w)
        h = last_r.bottom-axis_r.y
        rect = pg.Rect(SW/2-w/2,axis_r.y,w,h).inflate(space*2,space*2)
        pg.draw.rect(self.surface, UI['gray' if self.can_upgrade else 'dark1'], rect)
        self.surface.blit(axis_t,axis_r)
        self.surface.blit(cost_t,cost_r)
        self.surface.blit(last_t,last_r)

    # Coos text
    self.surface.blit(self.coos_text, self.coos_rect)

    # Craft button
    pg.draw.rect(self.display, UI['light2' if self.can_upgrade else 'light3'], self.upgrade_bg)
    self.display.blit(self.upgrade_text, self.upgrade_rect)