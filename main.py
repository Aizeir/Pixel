from threading import Thread
import pygame as pg, sys
from mainmenu import Mainmenu

from util.support import *
from world import World
import moderngl, array


class Game:
    def __init__(self):
        # Setup
        pg.init()
        self.screen = pg.display.set_mode((W, H), pg.OPENGL | pg.DOUBLEBUF | pg.RESIZABLE)
        pg.display.set_caption("PXelate [BÊTA]")
        pg.display.set_icon(load("assets/icon.png"))
        self.W,self.H,self.size = W, H, vec2(W,H)
        self.clock = pg.time.Clock()

        # Shaders
        self.ctx = moderngl.create_context()

        self.vert_buffer = self.ctx.buffer(data=array.array('f', [
            # vertices (center) + texture uv coords (topleft comme pygame)
            -1.0, 1.0, 0.0, 0.0,  # topleft
            1.0, 1.0, 1.0, 0.0,  # topright
            -1.0, -1.0, 0.0, 1.0,  # bottomleft
            1.0, -1.0, 1.0, 1.0,  # bottomright
        ]))

        default_vert = load_shader("default.vert")
        mainmenu_frag = load_shader("mainmenu.frag")
        world_frag = load_shader("world.frag")

        self.mainmenu_shader = self.ctx.program(vertex_shader=default_vert, fragment_shader=mainmenu_frag)
        self.mainmenu_render = self.ctx.vertex_array(self.mainmenu_shader, [(self.vert_buffer, '2f 2f', 'vert', 'texcoord')])
        self.world_shader = self.ctx.program(vertex_shader=default_vert, fragment_shader=world_frag)
        self.world_render = self.ctx.vertex_array(self.world_shader, [(self.vert_buffer, '2f 2f', 'vert', 'texcoord')])
        
        # Font
        self.font = font("dogica.ttf")
        self.fontbig = font("dogica.ttf", 24)
        self.fontpx = font("dogicapixel.ttf")
        self.fontsmall = font("dogica.ttf", 8)
        self.fonts = [self.font, self.fontbig, self.fontpx]

        # Scenes
        self.mainmenu = Mainmenu(self)
        self.world = None
        self.scene = self.mainmenu

        # Sounds
        self.music_idx = 0
        self.music(self.scene.music(self.music_idx))
        pg.mixer.music.set_endevent(MUSIC_END)
        sounds.setup()

        self.run()

    def music(self, idx):
        self.music_idx = idx
        musics = ["assets/sounds/music"+i for i in (".wav","2.ogg","3.ogg")]
        musics_vols = (0.8,0.3,0.8)
        pg.mixer.music.load(res(musics[idx]))
        pg.mixer.music.set_volume(musics_vols[idx])
        pg.mixer.music.play(0, fade_ms=1000)

    @thread
    def load_world(self, name, data, color, upgrade=False):
        # Changer le nom du la fenetre en "world"
        # Charger le monde (sauf si on revient dans le meme)
        if not(self.world and self.world.name == name and not upgrade):
            self.world = World(self, name, data, color)
        # Aller sur la scène world
        self.toggle("world")

    def toggle(self, scene):
        # World: Fade + World
        if scene == "world":
            self.scene = self.world
            self.world.transition.activate()
            self.world.transition_open = True
        # Main menu: Sauvegader monde + mainmenu
        elif scene == "mainmenu":
            pg.display.set_caption(f"PXelate [BÊTA]")
            self.world.save()
            self.scene = self.mainmenu

        # Mettre a jour la resolution
        self.scene.W, self.scene.H, self.scene.size = self.W,self.H,self.size
        # Programme d'ouverture
        self.scene.open()
        # Musique
        self.music(self.scene.music(self.music_idx))

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000

            for e in pg.event.get():
                # Quit (avec save)
                if e.type == pg.QUIT:
                    if self.scene == self.world:
                        self.world.save()
                    pg.quit()
                    sys.exit()

                # Screen resize
                elif e.type == pg.VIDEORESIZE:
                    self.W,self.H,self.size = *e.size, vec2(e.size)
                    self.scene.W, self.scene.H, self.scene.size = self.W,self.H,self.size

                # Jouer musique en boucle
                elif e.type == MUSIC_END:
                    self.music(self.scene.music(self.music_idx))

                # Event scene
                self.scene.event(e)
            
            
            self.scene.run(dt)
            pg.display.flip()

Game().run()