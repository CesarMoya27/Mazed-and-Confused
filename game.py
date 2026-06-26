import pygame
from confi import *
from character import *
from menu import MenuInicio  
from pausa import MenuPausa 
import random
import math

class Game:
    def __init__(self):
        #Creación de la pantalla:
        self.Screen=pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Mazed and Confused")

        self.Clock=pygame.time.Clock()
        self.Running=True

        #Control de estados del juego:
        self.State="MENU"  
        self.MainMenu=MenuInicio()
        self.PauseMenu=MenuPausa() 

        #Jugadores:
        self.Mario=Personaje(45, 45, 1)
        self.FireMario=Personaje(1225, 670, 2)

        #Mapa:
        self.Map=MAP
        self.Tiles=[]
        self.StarRect=None

        self.LastFlip=pygame.time.get_ticks()
        self.AlertFase=False
        self.AlertOn=True
        self.LastBlink=0

        #Se inicializa la lógica de los postes:
        self.LaserState={}
        self.InitLaserStates()

        #Fuentes:
        self.HudFont=pygame.font.Font(str(FONTDIR), 30)
        self.VictoryFont=pygame.font.Font(str(FONTDIR), 60)

        #Sprites de la partida:
            #Fondo
        self.GameBg=pygame.image.load(str(IMAGESDIR/"gamebg.png"))
        self.GameBg=ScaleImg(self.GameBg, 1.2)

            #Estrella:
        self.StarImage=pygame.image.load(str(IMAGESDIR/"star.png"))
        self.StarImage=ScaleImg(self.StarImage, 0.04)

            #Tiles:
        self.TileImage=pygame.image.load(str(IMAGESDIR/"tile.png")).convert_alpha()
        self.TileImage=pygame.transform.scale(self.TileImage, (TILE_W, TILE_H))

        #Para controlar las rondas:
        self.RoundStartTime=0
        self.FreezeDur=2000

        self.ShowingFinish=False
        self.RoundFinishTime=0
        self.RoundFinishDur=2000

        #Variables para las transiciones de fadein y fadeout:
        self.FadeSurface=pygame.Surface((SCREEN_W, SCREEN_H))
        self.FadeSurface.fill(BLACK)
        self.FadeAlpha=255
        self.FadeSpeed=7
        self.FadeMode="IN"
        self.NextState=None
        self.PendingAction=None

        #Variables para el sonido:
        self.MusicPlaying=False
        self.CurrentMusicType=None

        self.PauseSound=pygame.mixer.Sound(str(MUSICDIR/"pause.wav"))
        self.PauseSound.set_volume(0.5)

        self.FinishSound=pygame.mixer.Sound(str(MUSICDIR/"finish.wav"))
        self.FinishSound.set_volume(0.5)

    #Inicia la transición:
    def StartFade(self, mode, NextState=None, PendingAction=None):
        self.FadeMode=mode
        self.NextState=NextState
        self.PendingAction=PendingAction

        if mode=="IN":
            self.FadeAlpha=255
        elif mode=="OUT":
            self.FadeAlpha=0

    #Para manejar la opacidad y los cambios:
    def UpdateTransition(self):
        if self.FadeMode=="IN":
            self.FadeAlpha-=self.FadeSpeed
            if self.FadeAlpha<=0:
                self.FadeAlpha=0
                self.FadeMode=None
        
        elif self.FadeMode=="OUT":
            if self.MusicPlaying:
                pygame.mixer.music.fadeout(400)
                self.MusicPlaying=False

            self.FadeAlpha+=self.FadeSpeed
            if self.FadeAlpha>=255:
                self.FadeAlpha=255

                if self.PendingAction=="SALIR":
                    self.Running=False
                    return

                if self.NextState:
                    self.State=self.NextState
                    if self.NextState=="JUGANDO":
                        self.ResetGame()
                    
                    self.StartFade("IN")

    #Para dibujar la transición en pantalla:
    def DrawTransition(self):
        if self.FadeMode is not None or self.FadeAlpha>0:
            self.FadeSurface.set_alpha(self.FadeAlpha)
            self.Screen.blit(self.FadeSurface, (0, 0))

    #Método para reiniciar toda la partida:
    def ResetGame(self):
        self.MarioRound=0
        self.FireMarioRound=0
        self.Winner=None
        self.ResetRound()

    #Método encargada de reiniciar cada ronda:
    def ResetRound(self):
        self.Mario=Personaje(45, 45, 1)
        self.FireMario=Personaje(1225, 670, 2)

        self.LastFlip=pygame.time.get_ticks()
        self.AlertFase=False
        self.AlertOn=True
        self.LastBlink=0

        self.RoundStartTime=pygame.time.get_ticks()

        pygame.mixer.music.set_volume(0.3)

        self.InitLaserStates()

    #Para manejar las colisiones con el mapa:
    def UpdateCollision(self):
        self.Tiles=[]

        for Rowi, Row in enumerate(self.Map):
            for Coli, Tile in enumerate(Row):
                x=Coli*TILE_W
                y=Rowi*TILE_H

                RectTile=pygame.Rect(x, y, TILE_W, TILE_H)

                if Tile==1:
                    self.Tiles.append(RectTile)

                elif Tile==2:
                    Active=False

                    if Rowi%2==0 and Coli%2!=0:
                        LeftPost=(Rowi, Coli-1)
                        RightPost=(Rowi, Coli+1)

                        if LeftPost in self.LaserState and self.LaserState[LeftPost]=="RIGHT":
                            Active=True
                        elif RightPost in self.LaserState and self.LaserState[RightPost]=="LEFT":
                            Active=True

                        #Laser horizontal activo:
                        if Active:
                            LaserWidth=6
                            LaserRect=pygame.Rect(x, y+(TILE_H//2)-(LaserWidth//2), TILE_W, LaserWidth)
                            self.Tiles.append(LaserRect)
                    
                    elif Rowi%2!=0 and Coli%2==0:
                        TopPost=(Rowi-1, Coli)
                        BottomPost=(Rowi+1, Coli)

                        if TopPost in self.LaserState and self.LaserState[TopPost]=="DOWN":
                            Active=True
                        elif BottomPost in self.LaserState and self.LaserState[BottomPost]=="UP":
                            Active=True

                        if Active:
                            LaserWidth=6
                            LaserRect=pygame.Rect(x+(TILE_W//2)-(LaserWidth//2), y, LaserWidth, TILE_H)
                            self.Tiles.append(LaserRect)

                elif Tile==3:
                    self.StarRect=RectTile

    #Para las direcciones de los postes:
    def InitLaserStates(self):
        self.LaserState={}
        for Rowi, Row in enumerate(self.Map):
            for Coli, Tile in enumerate(Row):
                if Tile==1 and Rowi%2==0 and Coli%2==0:
                    self.LaserState[(Rowi, Coli)]=random.choice(["UP", "DOWN", "RIGHT", "LEFT"])

    #Método encargado de cambiar el laberinto:
    def FlipMaze(self):
        for key in self.LaserState:
            self.LaserState[key]=random.choice(["UP", "DOWN", "RIGHT", "LEFT"])

    #Método encargado de dibujar el laberinto:
    def DrawMaze(self):
        CurrentTime=pygame.time.get_ticks()

        if self.AlertFase:
            if CurrentTime-self.LastBlink>150:
                self.AlertOn=not self.AlertOn
                self.LastBlink=CurrentTime

        for Rowi, Row in enumerate(self.Map):
            for Coli, Tile in enumerate(Row):
                x=Coli*TILE_W
                y=Rowi*TILE_H

                if Tile==1:
                    self.Screen.blit(self.TileImage, (x, y))

                elif Tile==2:
                    Active=False
                    LaserVisualRect=None
                    LaserWidth=6

                    #Laser horizonta (fila par, columna impar):
                    if Rowi%2==0 and Coli%2!=0:
                        LeftPost=(Rowi, Coli-1)
                        RightPost=(Rowi, Coli+1)

                        #Si activa el poste izquierdo, apunta hacia la derecha, y viceversa:
                        if LeftPost in self.LaserState and self.LaserState[LeftPost]=="RIGHT":
                            Active=True
                        elif RightPost in self.LaserState and self.LaserState[RightPost]=="LEFT":
                            Active=True

                        if Active:
                            LaserVisualRect=pygame.Rect(x, y+(TILE_H//2)-(LaserWidth//2), TILE_W, LaserWidth)
                    
                    #Laser vertical (fila impar, columna par):
                    elif Rowi%2!=0 and Coli%2==0:
                        TopPost=(Rowi-1, Coli)
                        BottomPost=(Rowi+1, Coli)

                        #Si activa el laser superior, apunta hacia abajo, y viceversa:
                        if TopPost in self.LaserState and self.LaserState[TopPost]=="DOWN":
                            Active=True
                        elif BottomPost in self.LaserState and self.LaserState[BottomPost]=="UP":
                            Active=True

                        if Active:
                            LaserVisualRect=pygame.Rect(x+(TILE_W//2)-(LaserWidth//2), y, LaserWidth, TILE_H)
                    
                    #Si el laser está activo, se dibuja:
                    if Active and LaserVisualRect:
                        if self.AlertFase:
                            if self.AlertOn:
                                pygame.draw.rect(self.Screen, ORANGE, LaserVisualRect)
                        else:
                            pygame.draw.rect(self.Screen, L_BLUE, LaserVisualRect)

                elif Tile==3:
                    BeatSpeed=0.007
                    ScaleFactor=1.0+(math.sin(CurrentTime*BeatSpeed)*0.1)

                    OriWidth=self.StarImage.get_width()
                    OriHeight=self.StarImage.get_height()
                    AniStar=pygame.transform.scale(self.StarImage, (int(OriWidth*ScaleFactor), int(OriHeight*ScaleFactor)))

                    self.ImageStarRect=AniStar.get_rect()
                    self.ImageStarRect.centerx, self.ImageStarRect.centery=self.StarRect.centerx, self.StarRect.centery
                    self.Screen.blit(AniStar, self.ImageStarRect)

    #Método para dibujar el HUD en la partida:
    def DrawHud(self):
        CurrentTime=pygame.time.get_ticks()

        WavingSpeed=0.004
        WaveAmplitud=5
        YCenterText=25

        TextWaveY=YCenterText+int(math.sin(CurrentTime*WavingSpeed)*WaveAmplitud)

        ScoreText=f"Mario: {self.MarioRound} / F Mario: {self.FireMarioRound}"
        TextSurface=self.HudFont.render(ScoreText, True, WHITE)
        TextRect=TextSurface.get_rect(center=(SCREEN_W//2, TextWaveY))

        BgWidth=TextRect.width+20
        BgHeight=TextRect.height+10
        BgSurface=pygame.Surface((BgWidth, BgHeight), pygame.SRCALPHA)
        BgSurface.fill((0, 0, 0, 150))

        BgRect=BgSurface.get_rect(center=(SCREEN_W//2, YCenterText))

        self.Screen.blit(BgSurface, BgRect.topleft)
        self.Screen.blit(TextSurface, TextRect)

    def HandleEvents(self):
        if self.FadeMode is not None:
            pygame.event.clear()
            return

        MousePos=pygame.mouse.get_pos()
        
        for Event in pygame.event.get():
            if Event.type==pygame.QUIT:
                self.Running=False

            elif Event.type==pygame.KEYDOWN:
                if Event.key==pygame.K_ESCAPE:
                    if self.State=="JUGANDO":
                        self.State="PAUSA"
                        self.PauseSound.play()
                        pygame.mixer.music.set_volume(0.08)
                        
                    elif self.State=="MENU":
                        self.Running=False

                    elif self.State=="PAUSA":
                        self.State="JUGANDO"
                        pygame.mixer.music.set_volume(0.3)

                    elif self.State=="VICTORY":
                        self.StartFade("OUT", "MENU")

            elif Event.type==pygame.MOUSEBUTTONDOWN and Event.button==1:
                if self.State=="MENU":
                    Accion=self.MainMenu.CheckClicks(MousePos)
                    if Accion=="JUGAR":
                        self.StartFade("OUT", "JUGANDO")

                    elif Accion=="SALIR":
                        self.StartFade("OUT", PendingAction="SALIR")

                elif self.State=="PAUSA":
                    Accion=self.PauseMenu.CheckClicks(MousePos)
                    if Accion=="CONTINUAR":
                        self.State="JUGANDO"
                        pygame.mixer.music.set_volume(0.3)

                    elif Accion=="SALIR":
                        self.StartFade("OUT", "MENU")

    def Update(self):
        #Actualiza el fade:
        self.UpdateTransition()

        if self.FadeMode is None:
            if self.State=="MENU":
                if self.CurrentMusicType!="MENU":
                    pygame.mixer.music.load(str(MUSICDIR/"menutheme.mp3"))
                    pygame.mixer.music.play(-1)
                    pygame.mixer.music.set_volume(0.4)
                    self.CurrentMusicType="MENU"
                    self.MusicPlaying=True

            elif self.State=="JUGANDO":
                if self.CurrentMusicType!="JUGANDO":
                    pygame.mixer.music.load(str(MUSICDIR/"gametheme.ogg"))
                    pygame.mixer.music.play(-1)
                    pygame.mixer.music.set_volume(0.3)
                    self.CurrentMusicType="JUGANDO"
                    self.MusicPlaying=True

            elif self.State=="VICTORY":
                if self.CurrentMusicType!="VICTORY":
                    pygame.mixer.music.load(str(MUSICDIR/"victorytheme.mp3"))
                    pygame.mixer.music.play(-1)
                    pygame.mixer.music.set_volume(0.3)
                    self.CurrentMusicType="VICTORY"
                    self.MusicPlaying=True

        if self.State=="JUGANDO":
            CurrentTime=pygame.time.get_ticks()
            trans_time=CurrentTime-self.LastFlip

            if self.ShowingFinish:
                if CurrentTime-self.RoundFinishTime>=self.RoundFinishDur:
                    self.ShowingFinish=False

                    if self.MarioRound==2:
                        self.Winner="Mario"
                        self.StartFade("OUT", "VICTORY")
                    elif self.FireMarioRound==2:
                        self.Winner="Fire Mario"
                        self.StartFade("OUT", "VICTORY")
                    else:
                        self.ResetRound()
                return

            if CurrentTime-self.RoundStartTime<self.FreezeDur:
                self.UpdateCollision()
                return

            if trans_time>=FLIP_TIMER:
                self.FlipMaze()
                self.UpdateCollision()
                self.AlertFase=False
                self.LastFlip=CurrentTime
            elif trans_time>=(FLIP_TIMER-ALERT_TIMER):
                self.AlertFase=True

            self.UpdateCollision()
            self.Mario.update(self.Tiles)
            self.FireMario.update(self.Tiles)

            #Se verifican las colisiones para la victoria:
            if self.StarRect and not self.ShowingFinish and self.Winner is None:
                if self.Mario.Rect.colliderect(self.StarRect):
                    self.MarioRound+=1
                    self.ShowingFinish=True
                    self.RoundFinishTime=pygame.time.get_ticks()
                    self.FinishSound.play()
                    pygame.mixer.music.set_volume(0.08)

                elif self.FireMario.Rect.colliderect(self.StarRect):
                    self.FireMarioRound+=1
                    self.ShowingFinish=True
                    self.RoundFinishTime=pygame.time.get_ticks()
                    self.FinishSound.play()
                    pygame.mixer.music.set_volume(0.08)

    def Draw(self):
        if self.State=="MENU":
            self.MainMenu.Draw(self.Screen)
            
        elif self.State=="JUGANDO":
            self.Screen.blit(self.GameBg, (0, 0))
            self.DrawMaze()
            self.DrawHud()
            self.Mario.draw(self.Screen)
            self.FireMario.draw(self.Screen)

            #Para dibujar la ronda en pantalla:
            CurrentTime=pygame.time.get_ticks()

            if self.ShowingFinish:
                FinishText=self.VictoryFont.render(f"FINISH", True, YELLOW)
                FinishRect=FinishText.get_rect(center=(SCREEN_W//2, SCREEN_H//2))

                BgWidth=FinishRect.width+60
                BgHeight=FinishRect.height+30
                BgSurface=pygame.Surface((BgWidth, BgHeight), pygame.SRCALPHA)

                pygame.draw.rect(BgSurface, (0, 0, 0, 150), (0, 0, BgWidth, BgHeight), border_radius=12)
                BgRect=BgSurface.get_rect(center=(SCREEN_W//2, SCREEN_H//2))

                self.Screen.blit(BgSurface, BgRect.topleft)                
                self.Screen.blit(FinishText, FinishRect)

            elif CurrentTime-self.RoundStartTime<self.FreezeDur:
                ActualRound=self.MarioRound+self.FireMarioRound+1

                RoundText=self.VictoryFont.render(f"Ronda {ActualRound}", True, YELLOW)
                RoundRect=RoundText.get_rect(center=(SCREEN_W//2, SCREEN_H//2))

                BgWidth=RoundRect.width+60
                BgHeight=RoundRect.height+30
                BgSurface=pygame.Surface((BgWidth, BgHeight), pygame.SRCALPHA)

                pygame.draw.rect(BgSurface, (0, 0, 0, 150), (0, 0, BgWidth, BgHeight), border_radius=12)
                BgRect=BgSurface.get_rect(center=(SCREEN_W//2, SCREEN_H//2))

                self.Screen.blit(BgSurface, BgRect.topleft)     
                self.Screen.blit(RoundText, RoundRect)
            
        elif self.State=="PAUSA":
            self.Screen.blit(self.GameBg, (0, 0))
            self.DrawMaze()
            self.DrawHud()
            self.Mario.draw(self.Screen)
            self.FireMario.draw(self.Screen)
            self.PauseMenu.Draw(self.Screen)
        
        elif self.State=="VICTORY":
            self.Screen.blit(self.GameBg, (0, 0))

            WinnerText=f"{self.Winner}"
            TextSegment2=" GANA LA PARTIDA!"

            WinnerColor=RED if self.Winner=="Mario" else ORANGE

            SurfWinner=self.VictoryFont.render(WinnerText, True, WinnerColor)
            Surf2=self.VictoryFont.render(TextSegment2, True, YELLOW)

            TotalWidth=SurfWinner.get_width()+Surf2.get_width()

            StartX=(SCREEN_W-TotalWidth)//2
            CenterY=SCREEN_H//2

            CurrentX=StartX
            self.Screen.blit(SurfWinner, (CurrentX, CenterY))
            CurrentX+=SurfWinner.get_width()

            self.Screen.blit(Surf2, (CurrentX, CenterY))

            #Texto de retorno:
            ReturnText=self.HudFont.render("Presiona ESC para volver al menu principal", True, WHITE)
            ReturnRect=ReturnText.get_rect(center=(SCREEN_W//2, SCREEN_H//2+75))

            self.Screen.blit(ReturnText, ReturnRect)

        self.DrawTransition()
        pygame.display.flip()

    def run(self):
        while self.Running:
            self.HandleEvents()
            self.Update()
            self.Draw()
            self.Clock.tick(FPS)