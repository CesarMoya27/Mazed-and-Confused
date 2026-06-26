import pygame
from confi import *

class MenuPausa:
    def __init__(self):
        pygame.font.init()
        self.TitleFont=pygame.font.Font(str(FONTDIR), 70)
        self.ButtonsFont=pygame.font.Font(str(FONTDIR), 32)
        
        self.ContinueButtonRect=pygame.Rect(SCREEN_W//2-150, SCREEN_H//2-40, 300, 60)
        self.ExitButtonRect=pygame.Rect(SCREEN_W//2-150, SCREEN_H//2+50, 300, 60)

        #Textos del menú:
        self.TitleText=self.TitleFont.render("JUEGO EN PAUSA", True, ORANGE)
        self.TitleRect=self.TitleText.get_rect(center=(SCREEN_W//2, SCREEN_H//4))

        self.ContinueText=self.ButtonsFont.render("CONTINUAR", True, BLACK)
        self.ContinueTextRect=self.ContinueText.get_rect(center=self.ContinueButtonRect.center)

        self.ExitText=self.ButtonsFont.render("SALIR AL MENU", True, BLACK)
        self.ExitTextRect=self.ExitText.get_rect(center=self.ExitButtonRect.center)

        #Superficie oscura:
        self.DarkSurface=pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        self.DarkSurface.fill((0, 0, 0, 180))

        #Superficies transparentes para los botones:
        self.SurfButtonNormal=pygame.Surface((300, 60), pygame.SRCALPHA)
        self.SurfButtonHover=pygame.Surface((300, 60), pygame.SRCALPHA)

        #Botón Continuar:
        pygame.draw.rect(self.SurfButtonNormal, (0, 200, 100, 150), (0, 0, 300, 60), border_radius=10) 
        pygame.draw.rect(self.SurfButtonHover, (0, 255, 120, 220), (0, 0, 300, 60), border_radius=10)

        #Botón Salir:
        self.SurfExitNormal=pygame.Surface((300, 60), pygame.SRCALPHA)
        self.SurfExitHover=pygame.Surface((300, 60), pygame.SRCALPHA)
        
        pygame.draw.rect(self.SurfExitNormal, (230, 100, 50, 150), (0, 0, 300, 60), border_radius=10)
        pygame.draw.rect(self.SurfExitHover, (255, 50, 50, 220), (0, 0, 300, 60), border_radius=10)

    def CheckClicks(self, PosMouse):
        if self.ContinueButtonRect.collidepoint(PosMouse):
            return "CONTINUAR"
        elif self.ExitButtonRect.collidepoint(PosMouse):
            return "SALIR"
        return None

    def Draw(self, screen):
        screen.blit(self.DarkSurface, (0, 0))
        
        screen.blit(self.TitleText, self.TitleRect)
        
        MousePos=pygame.mouse.get_pos()
        if self.ContinueButtonRect.collidepoint(MousePos):
            screen.blit(self.SurfButtonHover, self.ContinueButtonRect.topleft)
        else:
            screen.blit(self.SurfButtonNormal, self.ContinueButtonRect.topleft)
            
        screen.blit(self.ContinueText, self.ContinueTextRect)
        
        if self.ExitButtonRect.collidepoint(MousePos):
            screen.blit(self.SurfExitHover, self.ExitButtonRect.topleft)
        else:
            screen.blit(self.SurfExitNormal, self.ExitButtonRect.topleft)
            
        screen.blit(self.ExitText, self.ExitTextRect)