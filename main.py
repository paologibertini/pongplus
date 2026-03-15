import os
import sys

# Ensure src is in the python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.game import Game
import arcade

def main():
    game = Game()
    game.setup() 
    arcade.run()

if __name__ == "__main__":
    main()

