"""Pixel Home: a pixel-art platformer made with Pygame and supplied sprite art.

START HERE: read the settings and LEVELS below, then look at Game.run() at the
bottom to see the main game loop. Each frame handles input, updates the game,
and draws the result.

Run in the VS Code terminal with: python main.py
"""
import math
import os
import sys
from array import array

import pygame

pygame.init()

# ---------------------------------------------------------------------------
# Easy-to-edit game settings
# ---------------------------------------------------------------------------
WIDTH, HEIGHT = 960, 600
# The graphics menu can trade visual detail for frame rate on slower PCs.
QUALITY_LEVELS = ("Low", "Medium", "High")
FPS_LIMITS = {"Low": 60, "Medium": 120, "High": 144}
# Physics values use pixels and seconds. A larger gravity makes falling faster.
GRAVITY = 1850
PLAYER_SPEED = 285
JUMP_SPEED = 690
JUMP_BUFFER_SECONDS = 0.14
COYOTE_TIME_SECONDS = 0.10
SAVE_FILE = "pixel_home_save.txt"
CHEAT_PASSWORD = "aiadb$2007"
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# RGB color values: each number goes from 0 (dark) to 255 (bright).
PALETTE = {
    "ink": (37, 45, 73), "cream": (255, 244, 207), "white": (255, 255, 255),
    "gold": (255, 198, 64), "pink": (244, 113, 139), "mint": (89, 207, 163),
}


# LEVELS is a list of dictionaries (one dictionary per level). Coordinates
# are pixels from the start of the level. A gap is (left, right); a platform
# is (left, top, width); a coin is (x, y); a spike group is (x, count).
# Change these values to create your own layouts.
LEVELS = [
    {"name":"Sunmeadow Trail", "sky":(119,205,245), "far":(98,177,179), "ground":(86,177,91), "floor":472, "length":2700,
     # The first raised platform is a little higher, but remains within jump height.
     "gaps":[(540,650),(1040,1150),(1660,1770),(2180,2290)], "platforms":[(760,386,144),(1320,360,144),(1900,400,150)],
     "coins":[(330,410),(485,390),(715,350),(805,350),(930,420),(1230,400),(1370,310),(1510,410),(1815,400),(1960,350),(2110,410),(2400,400)], "spikes":[(920,1),(1510,1),(2070,1)]},
    {"name":"Pinecone Pass", "sky":(100,187,222), "far":(65,139,143), "ground":(68,155,100), "floor":474, "length":3000,
     "gaps":[(450,570),(850,980),(1330,1450),(1810,1940),(2390,2520)], "platforms":[(650,400,130),(1050,365,140),(1530,390,130),(2070,350,150),(2620,395,150)],
     "coins":[(310,400),(630,350),(700,350),(1020,315),(1120,315),(1260,420),(1500,340),(1580,340),(1740,410),(2040,300),(2140,300),(2300,420),(2580,350),(2670,350),(2820,410)], "spikes":[(760,1),(1230,1),(1700,1),(2290,1),(2800,1)]},
    {"name":"Moonlit Marsh", "sky":(79,112,174), "far":(74,102,142), "ground":(74,148,137), "floor":468, "length":3150,
     "gaps":[(470,605),(930,1060),(1450,1580),(1990,2120),(2600,2735)], "platforms":[(670,383,135),(1110,345,145),(1650,380,130),(2180,340,150),(2800,390,145)],
     "coins":[(320,400),(640,335),(700,335),(870,410),(1080,300),(1170,300),(1370,410),(1610,330),(1690,330),(1900,410),(2150,290),(2240,290),(2500,405),(2770,335),(2860,335),(3000,400)], "spikes":[(780,1),(1260,1),(1860,1),(2460,1),(2960,1)],
     # Guard patrols are (left, right, ground height, slow speed).
     "guards":[(615,750,468,32),(1070,1210,468,34),(1600,1800,468,36)]},
    {"name":"Emberlight Ridge", "sky":(119,120,178), "far":(108,110,154), "ground":(189,115,83), "floor":470, "length":3300,
     "gaps":[(430,575),(870,1025),(1320,1475),(1780,1930),(2270,2430),(2780,2940)], "platforms":[(635,370,135),(1060,335,130),(1510,375,135),(1970,325,145),(2480,365,140),(3000,350,150)],
     "coins":[(300,400),(610,320),(680,320),(820,410),(1040,285),(1110,285),(1280,410),(1490,325),(1570,325),(1740,410),(1940,280),(2030,280),(2220,410),(2460,315),(2540,315),(2710,410),(2970,300),(3060,300),(3190,400)], "spikes":[(745,1),(1215,1),(1680,1),(2170,1),(2670,1),(3190,1)],
     "guards":[(595,705,470,30),(1030,1170,470,32),(1940,2110,470,34)]},
    {"name":"The Way Back", "sky":(255,190,139), "far":(218,145,123), "ground":(113,171,100), "floor":470, "length":2950,
     "gaps":[(520,650),(1000,1135),(1530,1660),(2070,2200)], "platforms":[(760,390,150),(1230,355,150),(1780,390,150),(2320,355,160)],
     "coins":[(320,400),(700,340),(780,340),(950,410),(1190,300),(1270,300),(1450,405),(1740,340),(1820,340),(1990,405),(2280,300),(2370,300),(2510,410),(2710,400)], "spikes":[(890,1),(1410,1),(1950,1),(2500,1)], "home":True},
]


def make_tone(freq=600, duration=.09, volume=.18, wave="square"):
    """Create a small sound in memory, so no separate audio files are needed.

    The array stores audio samples. The fade makes a sound end gently. If the
    computer has no audio device, return None so gameplay can continue.
    """
    try:
        rate = 22050
        samples = array("h")
        for i in range(int(rate * duration)):
            fade = max(0, 1 - i / (rate * duration))
            phase = 2 * math.pi * freq * i / rate
            sample = math.sin(phase) if wave == "sine" else (1 if math.sin(phase) >= 0 else -1)
            samples.append(int(32767 * volume * fade * sample))
        return pygame.mixer.Sound(buffer=samples.tobytes())
    except (pygame.error, OverflowError):
        return None


class Sound:
    """Keeps the sound effects together and handles mute/unmute."""
    def __init__(self):
        self.muted = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        except pygame.error:
            pass
        self.effects = {"jump":make_tone(470,.11,.10), "coin":make_tone(1050,.12,.14),
                        "death":make_tone(160,.3,.13,"sine"), "menu":make_tone(700,.06,.08),
                        "win":make_tone(740,.35,.12,"sine")}
    def play(self, name):
        # For example, play("coin") finds and plays the coin sound effect.
        effect = self.effects.get(name)
        if effect and not self.muted:
            effect.play()


class Player:
    """Stores the character's position, movement, physics, and appearance."""
    def __init__(self, name, hero_sprite=None):
        self.name = name
        self.hero_sprite = hero_sprite
        # Keep positions as decimals so slow movement stays smooth between frames.
        self.x, self.y = 100.0, 300.0
        # Velocity means how many pixels per second the player is moving.
        self.vx = self.vy = 0.0
        self.w, self.h = 42, 56
        self.grounded = False
        self.facing = 1
        self.anim = 0.0
        self.dead = False
        self.death_timer = 0.0
        self.fly_mode = False
        # Buffer remembers an early jump press; coyote time allows a tiny
        # grace period after walking off a ledge. Both make controls forgiving.
        self.jump_buffer = 0.0
        self.coyote_timer = 0.0

    @property
    def rect(self):
        # Rectangles make it easy for Pygame to check object collisions.
        return pygame.Rect(round(self.x), round(self.y), self.w, self.h)

    def update(self, dt, keys, solids):
        """Move the character for one frame; dt is time in seconds."""
        if self.dead:
            self.death_timer += dt
            return False
        self.jump_buffer = max(0.0, self.jump_buffer - dt)
        if self.grounded:
            self.coyote_timer = COYOTE_TIME_SECONDS
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)
        # Right moves forward and Left moves backward through the level.
        direction = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        self.vx = direction * PLAYER_SPEED
        if direction:
            self.facing = direction
            self.anim += dt * 12
        # Multiplying by dt makes speed consistent on fast and slow computers.
        self.x += self.vx * dt
        self.x = max(0, self.x)
        body = self.rect
        # Resolve horizontal collisions first, so walls/platform sides block us.
        for solid in solids:
            if body.colliderect(solid):
                if self.vx > 0: self.x = solid.left - self.w
                elif self.vx < 0: self.x = solid.right
                body = self.rect
        # Cheat flight bypasses gravity and vertical collisions. Up/Down control
        # altitude; Left/Right still move horizontally through the level.
        if self.fly_mode:
            vertical=int(keys[pygame.K_DOWN])-int(keys[pygame.K_UP])
            self.vy=vertical*PLAYER_SPEED
            self.y=max(0,min(HEIGHT-self.h,self.y+self.vy*dt))
            self.grounded=False
            self.jump_buffer=0.0
            return False
        # Apply gravity, then check both floor landings and platform ceilings.
        old_top = self.y
        old_bottom = self.y + self.h
        self.vy += GRAVITY * dt
        self.y += self.vy * dt
        self.grounded = False
        body = self.rect
        # Landing from above stops downward motion. Hitting the underside while
        # jumping places the player below the platform and sends them downward.
        for solid in solids:
            if not body.colliderect(solid):
                continue
            if self.vy >= 0 and old_bottom <= solid.top + 16:
                self.y = solid.top - self.h
                self.vy = 0
                self.grounded = True
                body = self.rect
            elif self.vy < 0 and old_top >= solid.bottom - 16:
                self.y = solid.bottom
                self.vy = 90  # a small downward rebound after bonking the barrier
                body = self.rect

        # A buffered jump fires as soon as the player is grounded, including
        # the landing frame. This avoids needing perfect input timing.
        if self.jump_buffer > 0 and (self.grounded or self.coyote_timer > 0):
            self.vy = -JUMP_SPEED
            self.grounded = False
            self.jump_buffer = 0.0
            self.coyote_timer = 0.0
            return True
        return False

    def request_jump(self):
        """Queue the jump briefly so a press just before landing is not lost."""
        if not self.dead:
            self.jump_buffer = JUMP_BUFFER_SECONDS

    def draw(self, surface, camera, now, flashing=False):
        # Subtract the camera position to convert world x to screen x.
        x, y = int(self.x-camera), int(self.y)
        if self.dead:
            # A quick, readable star-pop death effect.
            for i in range(8):
                angle = i * math.tau / 8
                radius = 12 + self.death_timer * 85
                px, py = x+self.w/2+math.cos(angle)*radius, y+self.h/2+math.sin(angle)*radius
                pygame.draw.rect(surface, PALETTE["gold"], (int(px),int(py),5,5))
            return
        # Flash every other frame after a coin lifeline to show brief protection.
        if flashing and int(now*18)%2==0:
            return
        bob = int(math.sin(self.anim) * 2) if self.grounded and abs(self.vx) else 0
        y += bob
        # Shadow and optional animated character sprite.
        pygame.draw.ellipse(surface, (45,71,74), (x-3,y+self.h-4,self.w+6,9))
        if self.hero_sprite:
            # Naruto's supplied pixel sprite is the visible in-game character.
            # A small stride bob gives the still pose motion as he travels.
            sprite=self.hero_sprite
            if self.facing<0:
                sprite=pygame.transform.flip(sprite,True,False)
            if not self.grounded:
                y += -2 if self.vy<0 else 2
            surface.blit(sprite,(x,y))
            return
        # If an image is missing, keep the original simple drawn character.
        pygame.draw.rect(surface, (62,55,99), (x+3,y+34,11,8))
        pygame.draw.rect(surface, (62,55,99), (x+18,y+34,11,8))
        # Bright teal coat, warm scarf, face and hair: deliberately original.
        pygame.draw.rect(surface, (27,133,154), (x+4,y+17,24,20))
        pygame.draw.rect(surface, (37,160,172), (x+7,y+19,18,13))
        pygame.draw.rect(surface, (247,128,83), (x+4,y+15,24,6))
        pygame.draw.rect(surface, (247,207,151), (x+5,y+3,22,17))
        pygame.draw.rect(surface, (70,54,82), (x+4,y+1,24,7))
        pygame.draw.rect(surface, (70,54,82), (x+1,y+4,7,7))
        eye_x = x+(21 if self.facing >= 0 else 9)
        pygame.draw.rect(surface, (42,48,68), (eye_x,y+9,3,4))
        pygame.draw.rect(surface, (255,255,255), (x+9,y+23,4,4))
        pygame.draw.rect(surface, (255,212,76), (x+14,y+22,5,6))


class Guard:
    """A small patrol enemy that walks slowly back and forth on the ground."""
    def __init__(self, left, right, ground_y, speed, sprite_frames=None):
        self.left = left
        self.right = right
        self.x = float(left)
        self.ground_y = ground_y
        self.speed = speed
        self.direction = 1
        self.anim = 0.0
        self.width = 20
        self.height = 36
        self.sprite_frames = sprite_frames or []

    @property
    def rect(self):
        # Guards patrol on the ground in Levels 3 and 4.
        return pygame.Rect(round(self.x), self.ground_y-self.height, self.width, self.height)

    def update(self, dt):
        self.x += self.speed * self.direction * dt
        self.anim += dt * 9
        if self.x <= self.left:
            self.x = self.left
            self.direction = 1
        elif self.x + self.width >= self.right:
            self.x = self.right - self.width
            self.direction = -1

    def draw(self, surface, camera, now):
        """Draw a tiny helmeted guard using chunky pixel-style shapes."""
        x = int(self.x-camera)
        y = self.ground_y-self.height
        if self.sprite_frames:
            # The supplied sticker GIF animates the little guards as they patrol.
            frame=self.sprite_frames[int(self.anim*.4)%len(self.sprite_frames)]
            if self.direction<0:
                frame=pygame.transform.flip(frame,True,False)
            surface.blit(frame,(x,y))
            return
        step = int(math.sin(self.anim)*2)
        # Feet and dark green armor.
        pygame.draw.rect(surface,(49,55,79),(x+3,y+20+step,6,5))
        pygame.draw.rect(surface,(49,55,79),(x+14,y+20-step,6,5))
        pygame.draw.rect(surface,(83,119,89),(x+3,y+10,17,12))
        pygame.draw.rect(surface,(112,151,101),(x+6,y+11,11,7))
        # Helmet, face, and one bright eye that faces along the patrol.
        pygame.draw.rect(surface,(61,72,80),(x+2,y+3,19,8))
        pygame.draw.rect(surface,(102,133,119),(x+5,y,13,6))
        pygame.draw.rect(surface,(235,194,135),(x+6,y+7,12,8))
        eye_x = x+(14 if self.direction>0 else 8)
        pygame.draw.rect(surface,(38,48,62),(eye_x,y+9,3,3))
        # A tiny orange pennant makes the moving enemy easy to spot.
        flag_x = x+19 if self.direction>0 else x-3
        pygame.draw.rect(surface,(226,126,81),(flag_x,y+8,4,3))


def draw_text(surface, font, text, color, pos, center=False):
    """Render text and place it by its top-left corner or its center."""
    image = font.render(str(text), True, color)
    rect = image.get_rect(center=pos) if center else image.get_rect(topleft=pos)
    surface.blit(image, rect)
    return rect


def rounded_panel(surface, rect, color=(28,48,77,225), border=(255,231,171), radius=13):
    """Draw a see-through rounded UI panel with a light outline."""
    layer = pygame.Surface((rect.width,rect.height), pygame.SRCALPHA)
    pygame.draw.rect(layer,color,layer.get_rect(),border_radius=radius)
    pygame.draw.rect(layer,border,layer.get_rect(),2,border_radius=radius)
    surface.blit(layer,rect.topleft)


class Game:
    """Owns the screen, menus, current level, camera, and overall game state."""
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH,HEIGHT))
        pygame.display.set_caption("Pixel Home — A little journey back")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 22, bold=True)
        self.small = pygame.font.SysFont("consolas", 16, bold=True)
        self.big = pygame.font.SysFont("consolas", 49, bold=True)
        self.sound = Sound()
        self.graphics_quality = "Medium"
        # Reuse this surface for scenery, then scale it to get crisp chunky pixels.
        self.background_canvas = pygame.Surface((WIDTH, HEIGHT))
        self.small_backgrounds = {
            "Low": pygame.Surface((WIDTH//3, HEIGHT//3)),
            "Medium": pygame.Surface((WIDTH//2, HEIGHT//2)),
        }
        # Load the provided anime art once at startup so it stays smooth in play.
        self.guard_frames = self.load_guard_frames()
        self.naruto_portrait = self.load_character_portrait(
            os.path.join(ASSET_DIR,"prepared","naruto.png"),(82,110))
        self.naruto_sprite = self.load_character_portrait(
            os.path.join(ASSET_DIR,"prepared","naruto.png"),(42,56))
        self.hinata_sprite = self.load_character_portrait(
            os.path.join(ASSET_DIR,"prepared","hinata.png"),(44,56))
        self.night_background = self.load_night_background()
        # Make a small collision mask shaped like one drawn spike triangle.
        # It is reused for all spikes instead of checking a wide rectangle.
        spike_image = pygame.Surface((25, 26), pygame.SRCALPHA)
        pygame.draw.polygon(spike_image, (255, 255, 255), [(0, 25), (12, 0), (24, 25)])
        self.spike_mask = pygame.mask.from_surface(spike_image)
        self.player_mask = pygame.mask.Mask((42, 56), fill=True)
        # state tells the game which screen or behavior is currently active.
        # Screens are states: menu, name, loading, playing, paused, and so on.
        self.state = "menu"
        self.menu_items = ["Start Game", "Load Game", "Restart Game", "Graphics: Medium", "Quit Game"]
        self.menu_index = 0
        self.name = "Naruto"
        self.cheat_unlocked = False
        self.password_input = ""
        self.password_error = ""
        self.password_return_state = "menu"
        self.level_index = 0
        self.total_coins = 0
        self.collected = set()
        self.guards = []
        self.invulnerability_timer = 0.0
        self.lifeline_notice = 0.0
        self.player = Player(self.name,self.naruto_sprite)
        self.camera = 0.0
        self.time = 0.0
        self.transition = 0.0
        self.message = ""
        self.load_save()

    def load_save(self):
        """Read a previous save, or use defaults if no save exists yet."""
        try:
            with open(SAVE_FILE,"r",encoding="utf-8") as f:
                parts=f.read().split("\n")
                if len(parts)>=3:
                    self.saved_name="Naruto"
                    self.saved_level=max(0,min(4,int(parts[1])))
                    self.saved_coins=max(0,int(parts[2]))
                    return
        except (OSError,ValueError):
            pass
        self.saved_name="Naruto"; self.saved_level=0; self.saved_coins=0

    def load_guard_frames(self):
        """Load the already-cut-out sticker GIF frames for the tiny guards."""
        frames=[]
        folder=os.path.join(ASSET_DIR,"prepared")
        for index in range(11):
            path=os.path.join(folder,f"guard_{index:02d}.png")
            try:
                cutout=pygame.image.load(path).convert_alpha()
                scale=min(18/cutout.get_width(),34/cutout.get_height())
                size=(max(1,int(cutout.get_width()*scale)),max(1,int(cutout.get_height()*scale)))
                small=pygame.transform.scale(cutout,size)
                frame=pygame.Surface((20,36),pygame.SRCALPHA)
                frame.blit(small,((20-size[0])//2,36-size[1]))
                frames.append(frame)
            except (OSError,pygame.error,ValueError):
                return []
        return frames

    def load_character_portrait(self,path,size):
        """Load a pre-cut transparent character portrait and scale it for the UI."""
        try:
            cutout=pygame.image.load(path).convert_alpha()
            return pygame.transform.scale(cutout,size)
        except (OSError,pygame.error,ValueError):
            return None

    def load_night_background(self):
        """Prepare the supplied night landscape as a seamless scrolling backdrop."""
        path=os.path.join(ASSET_DIR,"source","night_background.jpg")
        try:
            source=pygame.image.load(path).convert()
            fitted=pygame.transform.scale(source,(WIDTH,HEIGHT))
            mirrored=pygame.transform.flip(fitted,True,False)
            tile=pygame.Surface((WIDTH*2,HEIGHT))
            tile.blit(fitted,(0,0))
            tile.blit(mirrored,(WIDTH,0))
            return tile
        except (OSError,pygame.error):
            return None

    def save(self):
        """Remember the player's name, unlocked level, and coin total."""
        try:
            with open(SAVE_FILE,"w",encoding="utf-8") as f:
                # Saving a completed trail should load the next unlocked level.
                unlocked_level=min(4,self.level_index+1)
                f.write(f"Naruto\n{unlocked_level}\n{self.total_coins}")
        except OSError:
            pass

    def start_level(self, index):
        """Reset level-specific objects and show a short transition screen."""
        self.level_index=max(0,min(4,index))
        self.collected=set()
        self.invulnerability_timer=0.0
        self.lifeline_notice=0.0
        self.guards=[Guard(*guard_data,sprite_frames=self.guard_frames)
                     for guard_data in self.level().get("guards",[])]
        self.player=Player("Naruto",self.naruto_sprite)
        self.player.fly_mode=self.cheat_unlocked
        self.camera=0
        self.state="loading"
        self.transition=.75

    def level(self): return LEVELS[self.level_index]

    def make_solids(self):
        """Build collision rectangles for the floor and raised platforms."""
        data=self.level(); floor=data["floor"]
        gaps=data["gaps"]
        # Make a ground rectangle between each pair of gap coordinates.
        solids=[]; cursor=0
        for left,right in gaps:
            if cursor < left: solids.append(pygame.Rect(cursor,floor,left-cursor,HEIGHT-floor+100))
            cursor=right
        if cursor < data["length"]: solids.append(pygame.Rect(cursor,floor,data["length"]-cursor,HEIGHT-floor+100))
        for x,y,w in data["platforms"]: solids.append(pygame.Rect(x,y,w,18))
        return solids

    def draw_background(self, surface, data):
        """Draw the sky, sun, clouds, and distant hills behind the level."""
        # Work on a reusable surface. At the end we shrink and enlarge it with
        # nearest-neighbor scaling, which gives the scenery a pixel-art finish.
        art = self.background_canvas
        art.fill(data["sky"])
        # Gentle horizontal color bands add depth to the sky without assets.
        for stripe in range(12):
            light = 0.17 * (1-stripe/12)
            sky_color=tuple(int(channel+(255-channel)*light) for channel in data["sky"])
            pygame.draw.rect(art,sky_color,(0,stripe*32,WIDTH,33))
        # Soft pixel sun and layered, parallax hills.
        sun=(WIDTH-135,95) if self.level_index!=4 else (WIDTH-150,135)
        pygame.draw.circle(art,(255,230,147),sun,47)
        pygame.draw.circle(art,(255,244,194),sun,34)
        # The hills move only 22% as fast as the player: this is parallax.
        shift=int(self.camera*.22)
        # Higher quality draws more layers of distant hills and clouds.
        hill_bands = {"Low": 1, "Medium": 3, "High": 4}[self.graphics_quality]
        for band in range(hill_bands):
            color=data["far"] if band<2 else tuple(max(0,c-22) for c in data["far"])
            base=355+band*40
            points=[(-200,HEIGHT),( -200,base)]
            for i in range(13):
                xx=i*130-(shift%(130*2))-90
                peak=base-55-(i%3)*17
                points.extend([(xx,base),(xx+65,peak),(xx+130,base)])
            points.extend([(WIDTH+200,base),(WIDTH+200,HEIGHT)])
            pygame.draw.polygon(art,color,points)
        # Blocky clouds at differing parallax speeds.
        cloud_count = {"Low": 4, "Medium": 7, "High": 10}[self.graphics_quality]
        for i in range(cloud_count):
            cx=(i*195-int(self.camera*.12))%(WIDTH+240)-80
            cy=80+(i%3)*55
            pygame.draw.rect(art,(250,251,237),(cx,cy+8,74,20))
            pygame.draw.rect(art,(250,251,237),(cx+16,cy,37,22))
            pygame.draw.rect(art,(225,240,233),(cx+7,cy+24,57,5))
        # Tiny stepped trees sit in the distance and make each view feel lived in.
        tree_colors=[(45,112,103),(53,132,105),(73,145,111)]
        for i in range(12):
            tx=(i*112-int(self.camera*.14))%(WIDTH+120)-60
            ty=320+(i%3)*19
            tree_color=tree_colors[(i+self.level_index)%len(tree_colors)]
            pygame.draw.rect(art,(92,82,75),(tx+13,ty+25,7,27))
            pygame.draw.rect(art,tree_color,(tx+7,ty+13,19,20))
            pygame.draw.rect(art,tree_color,(tx+2,ty+21,29,14))
            pygame.draw.rect(art,tuple(min(255,c+23) for c in tree_color),(tx+10,ty+10,12,5))
        # The marsh gets a few glowing fireflies; the sunset level gets birds.
        if self.level_index==2:
            for i in range(9):
                fx=(i*137-int(self.camera*.08))%(WIDTH+30)
                fy=170+(i*47)%155+int(math.sin(self.time*2+i)*5)
                pygame.draw.rect(art,(238,232,151),(fx,fy,4,4))
                pygame.draw.rect(art,(176,209,154),(fx+1,fy+1,2,2))
        elif self.level_index==4:
            for i in range(3):
                bx=(160+i*210-int(self.camera*.1))%(WIDTH+40)
                by=145+(i%2)*35
                pygame.draw.rect(art,(120,94,97),(bx,by,10,3))
                pygame.draw.rect(art,(120,94,97),(bx+12,by+4,8,3))
        # Level 5 gets a home silhouette in the distance.
        if self.level_index==4:
            hx=WIDTH-280-int(max(0,self.player.x-1850)*.12)
            pygame.draw.rect(art,(247,216,166),(hx,280,125,100))
            pygame.draw.polygon(art,(177,82,82),[(hx-12,282),(hx+62,220),(hx+138,282)])
            pygame.draw.rect(art,(98,74,81),(hx+51,321,27,59))
            pygame.draw.rect(art,(252,227,136),(hx+17,301,24,25))
        # The supplied dark purple pixel landscape scrolls slowly in the menu
        # and moonlit marsh, giving those scenes an extra parallax layer.
        if self.night_background is not None and (self.state=="menu" or self.level_index==2):
            offset=int(self.camera*.16)%WIDTH
            art.blit(self.night_background,(-offset,0))
        pixel_step={"Low":3,"Medium":2,"High":1}[self.graphics_quality]
        if pixel_step>1:
            tiny=self.small_backgrounds[self.graphics_quality]
            pygame.transform.scale(art,tiny.get_size(),tiny)
            pygame.transform.scale(tiny,(WIDTH,HEIGHT),surface)
        else:
            surface.blit(art,(0,0))

    def draw_world(self):
        """Draw scenery and game objects for the current level."""
        data=self.level(); self.draw_background(self.screen,data)
        floor=data["floor"]; camera=self.camera
        # Animated water below every gap.
        for left,right in data["gaps"]:
            rect=pygame.Rect(int(left-camera),floor+10,right-left,HEIGHT-floor)
            pygame.draw.rect(self.screen,(53,153,190),rect)
            wave_count = {"Low": 2, "Medium": 4, "High": 6}[self.graphics_quality]
            for j in range(wave_count):
                yy=floor+20+j*15+int(math.sin(self.time*3+j)*3)
                pygame.draw.line(self.screen,(104,213,217),(int(left-camera)+8,yy),(int(right-camera)-8,yy),2)
        # Ground segments.
        for solid in self.make_solids():
            r=solid.move(-int(camera),0)
            if r.right<0 or r.left>WIDTH: continue
            if solid.height>80:
                pygame.draw.rect(self.screen,data["ground"],r)
                pygame.draw.rect(self.screen,tuple(min(255,c+40) for c in data["ground"]),(r.x,r.y,r.w,10))
                grass_step = {"Low": 48, "Medium": 24, "High": 18}[self.graphics_quality]
                for xx in range(r.left,r.right,grass_step):
                    pygame.draw.rect(self.screen,tuple(max(0,c-20) for c in data["ground"]),(xx-int(camera),r.y+18,12,8))
            else:
                pygame.draw.rect(self.screen,(116,83,79),(r.x,r.y+8,r.w,r.h-8))
                pygame.draw.rect(self.screen,(101,202,108),(r.x,r.y,r.w,10))
                for xx in range(r.x,r.right,22):
                    pygame.draw.rect(self.screen,(171,227,119),(xx,r.y-3,3,6))
        # Spikes, built from crisp triangles.
        for x,count in data["spikes"]:
            for i in range(count):
                xx=x+i*24-int(camera); yy=floor
                pygame.draw.polygon(self.screen,(242,235,213),[(xx,yy),(xx+12,yy-25),(xx+24,yy)])
                pygame.draw.line(self.screen,(190,91,94),(xx+12,yy-24),(xx+19,yy-5),2)
        # Coins bob slightly and sparkle on a simple timed cycle.
        # The index uniquely identifies a coin so we know which ones were taken.
        for idx,(x,y) in enumerate(data["coins"]):
            if idx in self.collected: continue
            yy=int(y+math.sin(self.time*4+idx)*4); xx=int(x-camera)
            pygame.draw.circle(self.screen,(255,235,137),(xx,yy),13)
            pygame.draw.circle(self.screen,(238,162,45),(xx,yy),10)
            pygame.draw.rect(self.screen,(255,226,104),(xx-2,yy-7,4,14))
            if int(self.time*5+idx)%4==0:
                pygame.draw.rect(self.screen,(255,255,222),(xx+13,yy-15,4,4))
        # Finish marker and final welcoming character.
        finish=data["length"]-110
        fx=int(finish-camera)
        pygame.draw.rect(self.screen,(249,239,209),(fx,floor-100,6,100))
        pygame.draw.polygon(self.screen,PALETTE["pink"],[(fx+6,floor-98),(fx+65,floor-82),(fx+6,floor-65)])
        if data.get("home"):
            hx=int(2700-camera)
            pygame.draw.rect(self.screen,(249,218,170),(hx,floor-155,150,155))
            pygame.draw.polygon(self.screen,(173,78,82),[(hx-14,floor-152),(hx+75,floor-226),(hx+164,floor-152)])
            pygame.draw.rect(self.screen,(100,68,75),(hx+61,floor-71,31,71))
            pygame.draw.circle(self.screen,(255,213,116),(hx+83,floor-38),3)
            pygame.draw.rect(self.screen,(112,180,218),(hx+19,floor-127,30,28))
            pygame.draw.rect(self.screen,(240,250,227),(hx+32,floor-127,4,28))
            pygame.draw.rect(self.screen,(240,250,227),(hx+19,floor-114,30,4))
            if self.hinata_sprite:
                # Hinata waits beside the door in the final home scene.
                self.screen.blit(self.hinata_sprite,(hx-49,floor-56))
            else:
                # Keep the original drawn welcome character if the image is missing.
                mx=hx-42; my=floor-54
                pygame.draw.ellipse(self.screen,(61,74,100),(mx-3,my+47,36,8))
                pygame.draw.polygon(self.screen,(189,101,144),[(mx+3,my+18),(mx+25,my+18),(mx+34,my+50),(mx-5,my+50)])
                pygame.draw.circle(self.screen,(246,204,157),(mx+14,my+12),13)
                pygame.draw.rect(self.screen,(90,64,83),(mx+1,my-2,26,8))
                pygame.draw.rect(self.screen,(90,64,83),(mx-1,my+1,7,15))
                pygame.draw.circle(self.screen,(255,215,94),(mx+28,my+1),4)
                pygame.draw.circle(self.screen,(255,250,225),(mx+17,my+10),2)
                pygame.draw.arc(self.screen,(130,65,77),(mx+13,my+12,9,6),0,math.pi,2)
        # Draw guards in the world so the camera scrolls past them too.
        for guard in self.guards:
            guard.draw(self.screen,camera,self.time)
        self.player.draw(self.screen,camera,self.time,flashing=self.invulnerability_timer>0)

    def draw_hud(self):
        """Draw the level name, character name, coin count, and control hint."""
        data=self.level()
        rounded_panel(self.screen,pygame.Rect(18,15,380,75))
        draw_text(self.screen,self.small,f"{self.player.name}'s journey",PALETTE["cream"],(34,23))
        draw_text(self.screen,self.small,f"LEVEL {self.level_index+1}/5  ·  {data['name']}",PALETTE["white"],(34,53))
        rounded_panel(self.screen,pygame.Rect(WIDTH-158,17,137,51),color=(28,48,77,215))
        draw_text(self.screen,self.font,f"✦ {self.total_coins}",PALETTE["gold"],(WIDTH-140,27))
        if self.lifeline_notice>0:
            draw_text(self.screen,self.small,"GUARD LIFELINE! 5 COINS USED",PALETTE["gold"],(WIDTH//2,35),center=True)
        if self.cheat_unlocked:
            draw_text(self.screen,self.small,"FLIGHT MODE UNLOCKED",PALETTE["mint"],(WIDTH//2,70),center=True)
        draw_text(self.screen,self.small,"LEFT / RIGHT  MOVE     UP  JUMP",PALETTE["white"],(WIDTH//2,HEIGHT-29),center=True)

    def draw_menu(self):
        """Draw the animated title screen and its five menu choices."""
        data=LEVELS[0]; self.draw_background(self.screen,data)
        # A preview scene along the bottom.
        pygame.draw.rect(self.screen,(96,192,97),(0,450,WIDTH,150))
        for i in range(13):
            x=i*90; pygame.draw.rect(self.screen,(111,76,71),(x+15,380,17,70)); pygame.draw.circle(self.screen,(49,143,95),(x+23,367),34)
        if self.naruto_portrait:
            # Show the selected hero artwork beside the menu choices.
            self.screen.blit(self.naruto_portrait,(820,340))
        panel=pygame.Rect(220,70,520,465); rounded_panel(self.screen,panel,color=(29,54,76,236))
        draw_text(self.screen,self.big,"PIXEL HOME",PALETTE["cream"],(WIDTH//2,132),center=True)
        draw_text(self.screen,self.small,"A little journey back",(154,224,216),(WIDTH//2,171),center=True)
        for i,item in enumerate(self.menu_items):
            yy=220+i*49+int(math.sin(self.time*2+i)*3)
            active=i==self.menu_index
            text_color=PALETTE["gold"] if active else PALETTE["white"]
            button_color=(73,106,117) if active else (43,70,87)
            pygame.draw.rect(self.screen,button_color,(310,yy-19,340,38),border_radius=9)
            pygame.draw.rect(self.screen,(156,193,179) if active else (92,121,132),
                             (310,yy-19,340,38),2,border_radius=9)
            if active:
                draw_text(self.screen,self.font,">",PALETTE["pink"],(330,yy))
            draw_text(self.screen,self.font,item,text_color,(WIDTH//2,yy),center=True)
        if self.cheat_unlocked:
            draw_text(self.screen,self.small,"SECRET FLIGHT MODE UNLOCKED",PALETTE["gold"],(WIDTH//2,550),center=True)
        draw_text(self.screen,self.small,"CLICK / TAP AN OPTION  OR  UP / DOWN + ENTER",PALETTE["cream"],(WIDTH//2,485),center=True)

    def draw_overlay(self, title, lines, clickable_rows=()):
        """Put a dark transparent layer and message box over the game."""
        veil=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA); veil.fill((13,25,42,155)); self.screen.blit(veil,(0,0))
        box=pygame.Rect(230,165,500,270); rounded_panel(self.screen,box,color=(31,53,75,246))
        draw_text(self.screen,self.big,title,PALETTE["cream"],(WIDTH//2,220),center=True)
        for i,line in enumerate(lines):
            y=300+i*42
            if i in clickable_rows:
                pygame.draw.rect(self.screen,(63,94,105),(280,y-18,400,36),border_radius=8)
                pygame.draw.rect(self.screen,(156,193,179),(280,y-18,400,36),1,border_radius=8)
            draw_text(self.screen,self.font,line,PALETTE["white"],(WIDTH//2,y),center=True)

    def do_menu_action(self):
        """Run whichever menu choice is currently highlighted."""
        self.sound.play("menu")
        action=self.menu_items[self.menu_index]
        if action=="Start Game":
            self.name="Naruto"; self.total_coins=0; self.start_level(0)
        elif action=="Load Game":
            self.name="Naruto"; self.total_coins=self.saved_coins; self.start_level(self.saved_level)
        elif action=="Restart Game":
            self.name="Naruto"; self.total_coins=0; self.start_level(0)
        elif action.startswith("Graphics:"):
            next_index=(QUALITY_LEVELS.index(self.graphics_quality)+1)%len(QUALITY_LEVELS)
            self.graphics_quality=QUALITY_LEVELS[next_index]
            self.menu_items[3]=f"Graphics: {self.graphics_quality}"
        elif action=="Quit Game": pygame.quit(); sys.exit()

    def code_button_rect(self):
        """The small top-corner button that opens the password popup."""
        if self.state in ("playing","paused","dead","complete","loading","ending"):
            return pygame.Rect(WIDTH-108,75,91,32)
        return pygame.Rect(WIDTH-108,16,91,32)

    def open_password_popup(self):
        self.password_return_state=self.state
        self.password_input=""
        self.password_error=""
        self.state="password"

    def submit_password(self):
        """Unlock flight only when the exact secret password is entered."""
        if self.password_input==CHEAT_PASSWORD:
            self.cheat_unlocked=True
            self.player.fly_mode=True
            self.sound.play("win")
            self.state=self.password_return_state
        else:
            self.password_error="That password did not work. Try again."

    def handle_mouse_click(self,position):
        """Handle mouse/touch selection on menus and message screens."""
        if self.state!="password" and self.code_button_rect().collidepoint(position):
            self.open_password_popup()
            return
        if self.state=="password":
            if pygame.Rect(330,350,130,42).collidepoint(position):
                self.submit_password()
            elif pygame.Rect(500,350,130,42).collidepoint(position):
                self.state=self.password_return_state
            return
        if self.state=="menu":
            for index in range(len(self.menu_items)):
                if pygame.Rect(310,201+index*49,340,38).collidepoint(position):
                    self.menu_index=index
                    self.do_menu_action()
                    return
        # Message options are arranged as centered rows in draw_overlay().
        if not (230<=position[0]<=730):
            return
        row=(position[1]-279)//42
        if self.state=="paused":
            if row==0: self.state="playing"
            elif row==1: self.start_level(self.level_index)
            elif row==2: self.state="menu"
        elif self.state=="dead":
            if row==1: self.start_level(self.level_index)
            elif row==2: self.state="menu"
        elif self.state=="complete":
            if self.level_index<4 and row==2:
                self.start_level(self.level_index+1)
            elif self.level_index==4 and row==1:
                self.state="ending"
        elif self.state=="ending" and self.player.x>=2640:
            self.state="menu"

    def draw_code_button(self):
        """Draw the password shortcut in the upper corner."""
        rect=self.code_button_rect()
        rounded_panel(self.screen,rect,color=(42,61,81,235),border=(255,224,150),radius=8)
        draw_text(self.screen,self.small,"CODE",PALETTE["gold"],rect.center,center=True)

    def draw_password_popup(self):
        """Show a password field plus clickable submit and close buttons."""
        veil=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
        veil.fill((13,25,42,175))
        self.screen.blit(veil,(0,0))
        box=pygame.Rect(230,165,500,270)
        rounded_panel(self.screen,box,color=(31,53,75,248))
        draw_text(self.screen,self.big,"SECRET CODE",PALETTE["cream"],(WIDTH//2,220),center=True)
        draw_text(self.screen,self.font,"Enter the password to unlock flight",PALETTE["white"],(WIDTH//2,268),center=True)
        field=pygame.Rect(300,286,360,42)
        rounded_panel(self.screen,field,color=(16,31,50,255),border=(154,213,206),radius=7)
        shown=self.password_input if self.password_input else "Type password here"
        shown_color=PALETTE["cream"] if self.password_input else (167,184,195)
        draw_text(self.screen,self.small,shown,shown_color,field.center,center=True)
        for rect,label in ((pygame.Rect(330,350,130,42),"UNLOCK"),(pygame.Rect(500,350,130,42),"CLOSE")):
            rounded_panel(self.screen,rect,color=(64,100,112,245),border=(255,224,150),radius=8)
            draw_text(self.screen,self.small,label,PALETTE["white"],rect.center,center=True)
        hint=self.password_error or "ENTER to submit    ESC to close"
        hint_color=PALETTE["pink"] if self.password_error else PALETTE["cream"]
        draw_text(self.screen,self.small,hint,hint_color,(WIDTH//2,416),center=True)

    def handle_event(self,event):
        """React to one Pygame event, such as a key press or window close."""
        if event.type==pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type==pygame.MOUSEMOTION and self.state=="menu":
            for i in range(len(self.menu_items)):
                if pygame.Rect(310,201+i*49,340,38).collidepoint(event.pos):
                    self.menu_index=i
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            self.handle_mouse_click(event.pos)
            return
        if event.type==pygame.FINGERDOWN:
            self.handle_mouse_click((int(event.x*WIDTH),int(event.y*HEIGHT)))
            return
        if event.type!=pygame.KEYDOWN:
            return
        if event.key==pygame.K_m:
            self.sound.muted=not self.sound.muted
        if self.state=="password":
            if event.key==pygame.K_RETURN:
                self.submit_password()
            elif event.key==pygame.K_BACKSPACE:
                self.password_input=self.password_input[:-1]
                self.password_error=""
            elif event.key==pygame.K_ESCAPE:
                self.state=self.password_return_state
            elif event.unicode and event.unicode.isprintable() and len(self.password_input)<32:
                self.password_input+=event.unicode
                self.password_error=""
            return
        if event.key==pygame.K_c:
            self.open_password_popup()
            return
        if self.state=="menu":
            if event.key in (pygame.K_UP,pygame.K_DOWN):
                self.menu_index=(self.menu_index+(1 if event.key==pygame.K_DOWN else -1))%len(self.menu_items)
                self.sound.play("menu")
            elif event.key in (pygame.K_RETURN,pygame.K_SPACE):
                self.do_menu_action()
        elif self.state=="playing":
            if event.key==pygame.K_ESCAPE:
                self.state="paused"
            elif event.key==pygame.K_UP and not self.player.fly_mode:
                self.player.request_jump()
            elif event.key==pygame.K_r and self.player.dead:
                self.start_level(self.level_index)
        elif self.state=="paused":
            if event.key in (pygame.K_ESCAPE,pygame.K_RETURN): self.state="playing"
            elif event.key==pygame.K_r: self.start_level(self.level_index)
            elif event.key==pygame.K_q: self.state="menu"
        elif self.state=="dead":
            if event.key in (pygame.K_r,pygame.K_RETURN,pygame.K_SPACE): self.start_level(self.level_index)
            elif event.key==pygame.K_ESCAPE: self.state="menu"
        elif self.state=="complete":
            if event.key in (pygame.K_RETURN,pygame.K_SPACE):
                if self.level_index<4: self.start_level(self.level_index+1)
                else: self.state="ending"
            elif event.key==pygame.K_ESCAPE: self.state="menu"
        elif self.state=="ending":
            if event.key in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_ESCAPE) and self.player.x>=2640:
                self.state="menu"

    def update(self,dt):
        """Advance timers, physics, camera, coins, hazards, and level progress."""
        self.time+=dt
        self.invulnerability_timer=max(0.0,self.invulnerability_timer-dt)
        self.lifeline_notice=max(0.0,self.lifeline_notice-dt)
        if self.state=="loading":
            self.transition-=dt
            if self.transition<=0: self.state="playing"
        if self.state=="ending":
            # Let the player take the last few gentle steps to the front door.
            self.player.x=min(2640,self.player.x+95*dt)
            self.camera=max(0,min(self.player.x-WIDTH*.38,LEVELS[4]["length"]-WIDTH))
            return
        if self.state!="playing": return
        # get_pressed checks held keys, which makes movement continuous.
        keys=pygame.key.get_pressed()
        solids=self.make_solids()
        for guard in self.guards:
            guard.update(dt)
        if self.player.update(dt,keys,solids):
            self.sound.play("jump")
        data=self.level()
        # Keep the player around 38% across the screen as the world scrolls.
        self.camera=max(0,min(self.player.x-WIDTH*.38,data["length"]-WIDTH))
        if not self.player.dead:
            for idx,(x,y) in enumerate(data["coins"]):
                coin_rect=pygame.Rect(x-12,y-14,24,28)
                if idx not in self.collected and self.player.rect.colliderect(coin_rect):
                    self.collected.add(idx); self.total_coins+=1; self.sound.play("coin")
            # Test overlap against each triangle's actual pixel mask. This
            # avoids dying when the player clears the sloped sides of a spike.
            for x,count in data["spikes"]:
                for spike_number in range(count):
                    spike_x=x+spike_number*24
                    spike_offset=(round(spike_x-self.player.x), round(data["floor"]-25-self.player.y))
                    if self.player_mask.overlap(self.spike_mask,spike_offset):
                        self.player.dead=True; self.sound.play("death"); break
                if self.player.dead: break
            # A patrolling guard costs five coins as a one-hit shield.
            # Brief invulnerability prevents one overlap from charging twice.
            if not self.player.dead and self.invulnerability_timer<=0:
                for guard in self.guards:
                    if self.player.rect.colliderect(guard.rect):
                        if self.total_coins>=5:
                            self.total_coins-=5
                            self.invulnerability_timer=1.1
                            self.lifeline_notice=1.4
                            # Turn the guard away from the protected player.
                            guard.direction=-1 if guard.x < self.player.x else 1
                        else:
                            self.player.dead=True
                            self.sound.play("death")
                        break
            if self.player.y>HEIGHT+70:
                self.player.dead=True; self.sound.play("death")
            finish_x = 2550 if data.get("home") else data["length"]-150
            if self.player.x>=finish_x:
                self.state="complete"; self.save(); self.sound.play("win")
        elif self.player.death_timer>.45:
            self.state="dead"

    def draw(self):
        """Choose the right screen for this state, then display it."""
        if self.state=="menu": self.draw_menu()
        elif self.state=="password":
            if self.password_return_state=="menu":
                self.draw_menu()
            else:
                self.draw_world(); self.draw_hud()
            self.draw_password_popup()
        elif self.state in ("playing","paused","dead","complete","loading","ending"):
            self.draw_world(); self.draw_hud()
            if self.state=="paused": self.draw_overlay("PAUSED",["ESC / ENTER   Resume","R   Restart level","Q   Main menu"],(0,1,2))
            elif self.state=="dead": self.draw_overlay("OH NO!",["The path got tricky.","Press R or ENTER to try again","ESC   Main menu"],(1,2))
            elif self.state=="complete":
                if self.level_index<4: self.draw_overlay("TRAIL COMPLETE!",[f"You finished {self.level()['name']}!",f"Coins collected: {len(self.collected)}","Press ENTER for the next level"],(2,))
                else: self.draw_overlay("HOME IS CLOSE",["One last step toward the door...","Press ENTER to continue"],(1,))
            elif self.state=="loading": self.draw_overlay("GETTING READY...",["✦     ✦     ✦     ✦"])
            elif self.state=="ending": self.draw_overlay("HINATA!",["You've reached Hinata, Naruto!","She's happy to see you home.","Press ENTER when you are ready"],(2,))
        draw_text(self.screen,self.small,"M  MUTE / UNMUTE",(250,249,226),(WIDTH-172,HEIGHT-27))
        if self.state!="password":
            self.draw_code_button()
        pygame.display.flip()

    def run(self):
        """Main loop: process input, update the game, and draw each frame."""
        while True:
            # Limit huge frame jumps (for example after dragging the window).
            # Medium runs at up to 120 FPS; Low reduces the cap for slower PCs.
            dt=min(self.clock.tick(FPS_LIMITS[self.graphics_quality])/1000,1/60)
            for event in pygame.event.get(): self.handle_event(event)
            self.update(dt); self.draw()


if __name__=="__main__":
    Game().run()
