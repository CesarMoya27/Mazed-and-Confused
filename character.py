import pygame
from confi import *
from load_functions import *

class Personaje:
    def __init__(self, x, y, Type):
        self.x=x
        self.dx=0
        self.y=y
        self.dy=0

        self.Type=Type

        self.Rect=pygame.Rect(self.x, self.y, PLAYER_W, PLAYER_H)
        self.Rect.center=(self.x, self.y)

        #Para manejar la sprite sheet:
        if self.Type==1:
            self.SpriteSheet=pygame.image.load(str(IMAGESDIR/"mario.png")).convert_alpha()
        elif self.Type==2:
            self.SpriteSheet=pygame.image.load(str(IMAGESDIR/"firemario.png")).convert_alpha()
        
        self.Animations={'down': [], 'left': [], 'right': [], 'up': []}

        W=self.SpriteSheet.get_width()
        H=self.SpriteSheet.get_height()

        FrameW=W//3
        FrameH=H//4

        DirRows=['down', 'left', 'right', 'up']

        for Row, DirName in enumerate(DirRows):
            for Col in range (3):
                Cut=pygame.Rect(Col*FrameW, Row*FrameH, FrameW, FrameH)
                Frame=self.SpriteSheet.subsurface(Cut)
                Frame=ScaleImg(Frame, 0.4)
                self.Animations[DirName].append(Frame)
        
        self.Dir='down'
        self.CurrentFrame=0
        self.AnimationSpeed=0.15
        self.Image=self.Animations[self.Dir][1]

        self.Rect=pygame.Rect(self.x, self.y, PLAYER_W, PLAYER_H)
        self.Rect.center=(self.x, self.y)

    def handle_events(self):
        self.dx=0
        self.dy=0
        keys=pygame.key.get_pressed()
        if self.Type==1:
            if keys[pygame.K_d]:
                self.dx=PLAYER_SPEED
                self.Dir='right'
            if keys[pygame.K_a]:
                self.dx=-PLAYER_SPEED
                self.Dir='left'
            if keys[pygame.K_s]:
                self.dy=PLAYER_SPEED
                self.Dir='down'
            if keys[pygame.K_w]:
                self.dy=-PLAYER_SPEED
                self.Dir='up'

        elif self.Type==2:
            if keys[pygame.K_RIGHT]:
                self.dx=PLAYER_SPEED
                self.Dir='right'
            if keys[pygame.K_LEFT]:
                self.dx=-PLAYER_SPEED
                self.Dir='left'
            if keys[pygame.K_DOWN]:
                self.dy=PLAYER_SPEED
                self.Dir='down'
            if keys[pygame.K_UP]:
                self.dy=-PLAYER_SPEED
                self.Dir='up'
            
    def update(self, Tiles):
        self.handle_events()

        #Actualización de las animaciones:
        if self.dx!=0 or self.dy!=0:
            self.CurrentFrame+=self.AnimationSpeed
            if self.CurrentFrame>=len(self.Animations[self.Dir]):
                self.CurrentFrame=0
            self.Image=self.Animations[self.Dir][int(self.CurrentFrame)]
        else:
            self.Image=self.Animations[self.Dir][1]

        self.x+=self.dx
        self.Rect.centerx=self.x

        for Tile in Tiles:
            if self.Rect.colliderect(Tile):
                if self.dx>0:
                    self.Rect.right=Tile.left
                elif self.dx<0:
                    self.Rect.left=Tile.right
                else:
                    if abs(self.Rect.left-Tile.right)<abs(self.Rect.right-Tile.left):
                        self.Rect.left=Tile.right
                    else:
                        self.Rect.right=Tile.left
                
                self.x=self.Rect.centerx
        
        self.y+=self.dy
        self.Rect.centery=self.y

        for Tile in Tiles:
            if self.Rect.colliderect(Tile):
                if self.dy>0:
                    self.Rect.bottom=Tile.top
                elif self.dy<0:
                    self.Rect.top=Tile.bottom
                else:
                    if abs(self.Rect.top-Tile.bottom)<abs(self.Rect.bottom-Tile.top):
                        self.Rect.top=Tile.bottom
                    else:
                        self.Rect.bottom=Tile.top
                
                self.y=self.Rect.centery

    def draw(self, screen):
        ImageRect=self.Image.get_rect()
        ImageRect.midbottom=self.Rect.midbottom
        screen.blit(self.Image, ImageRect)
        #pygame.draw.rect(screen, RED, self.Rect) #HitBox