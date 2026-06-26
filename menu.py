import pygame
from confi import *
from load_functions import *

class MenuInicio:
    def __init__(self):
        pygame.font.init()
        self.FontTitle=pygame.font.Font(str(FONTDIR), 80)
        self.ButtonsFont=pygame.font.Font(str(FONTDIR), 40)

        #Imágenes para los botones:        
        self.PlayButtonImg=pygame.image.load(str(IMAGESDIR/"play.png"))
        self.PlayButtonImg=ScaleImg(self.PlayButtonImg, 1)
        self.PlayButtonRect=self.PlayButtonImg.get_rect(center=(SCREEN_W//2, SCREEN_H//1.8))

        self.ExitButtonImg=pygame.image.load(str(IMAGESDIR/"exit.png"))
        self.ExitButtonImg=ScaleImg(self.ExitButtonImg, 1)
        self.ExitButtonRect=self.ExitButtonImg.get_rect(center=(SCREEN_W//2, SCREEN_H//1.5))

        #Se carga la imagen de fondo:
        self.BgImage=pygame.image.load(str(IMAGESDIR/"bg.png")).convert()
        self.BgImage=ScaleImg(self.BgImage, 1.2)

        #Para el movimiento del fondo:
        self.BgWidth=self.BgImage.get_width()
        self.Bgx=0
        self.BgSpeed=2

        #Se cargan las imágenes del título:
        self.MazedImage=pygame.image.load(str(IMAGESDIR/"mazed.png"))
        self.MazedImage=ScaleImg(self.MazedImage, 1.8)
        self.MazedRect=self.MazedImage.get_rect(center=(SCREEN_W//2, -100))

        self.AndImage=pygame.image.load(str(IMAGESDIR/"and.png"))
        self.AndImage=ScaleImg(self.AndImage, 1.5)
        self.AndRect=self.AndImage.get_rect(center=(SCREEN_W//2, -250))

        self.ConfusedImage=pygame.image.load(str(IMAGESDIR/"confused.png"))
        self.ConfusedImage=ScaleImg(self.ConfusedImage, 1.8)
        self.ConfusedRect=self.ConfusedImage.get_rect(center=(SCREEN_W//2, -400))

        #Para la animación de intro:
        self.IntroFinished=False

        #Las Y objetivos:
        self.TargetMazedY=SCREEN_H//7
        self.TargetAndY=SCREEN_H//4
        self.TargetConfusedY=SCREEN_H//2.7

    def CheckClicks(self, pos_mouse):
        if self.PlayButtonRect.collidepoint(pos_mouse):
            return "JUGAR"
        elif self.ExitButtonRect.collidepoint(pos_mouse):
            return "SALIR"
        return None
    
    def UpdateBackground(self):
        self.Bgx+=self.BgSpeed

        if self.Bgx>=self.BgWidth:
            self.Bgx=0

    def UpdateAnimation(self):
        if not self.IntroFinished:
            Smooth=0.08

            self.MazedRect.centery+=(self.TargetMazedY-self.MazedRect.centery)*Smooth
            self.AndRect.centery+=(self.TargetAndY-self.AndRect.centery)*Smooth
            self.ConfusedRect.centery+=(self.TargetConfusedY-self.ConfusedRect.centery)*Smooth

            if abs(self.ConfusedRect.centery-self.TargetConfusedY)<1:
                self.MazedRect.centery=self.TargetMazedY
                self.AndRect.centery=self.TargetAndY
                self.ConfusedRect.centery=self.TargetConfusedY
                self.IntroFinished=True

    def Draw(self, screen):
        #Para crear el desplazamiento del fondo:
        self.UpdateBackground()
        self.UpdateAnimation()
        screen.blit(self.BgImage, (self.Bgx, 0))
        screen.blit(self.BgImage, (self.Bgx-self.BgWidth, 0))
        
        screen.blit(self.MazedImage, self.MazedRect)
        screen.blit(self.AndImage, self.AndRect)
        screen.blit(self.ConfusedImage, self.ConfusedRect)
        
        MousePos=pygame.mouse.get_pos()
        
        if self.PlayButtonRect.collidepoint(MousePos):
            pygame.draw.rect(screen, L_BLUE, self.PlayButtonRect, border_radius=10)
            
        screen.blit(self.PlayButtonImg, self.PlayButtonRect)
        
        if self.ExitButtonRect.collidepoint(MousePos):
            pygame.draw.rect(screen, RED, self.ExitButtonRect, border_radius=10)

        screen.blit(self.ExitButtonImg, self.ExitButtonRect)