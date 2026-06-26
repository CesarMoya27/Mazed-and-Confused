import pygame
import sys
from game import Game

def main():
    try:
        #Inicializar pygame:
        pygame.init()
        pygame.mixer.init()

        #Crear y ejecutar el juego:
        game=Game()
        game.run()

        pygame.display.quit()
        pygame.mixer.quit()

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
    
if __name__=="__main__":
    main()
    sys.exit()
