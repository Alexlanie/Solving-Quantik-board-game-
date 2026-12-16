# Solving-Quantik-board-game-
In this repository we explain how to solve the board game Quantik and we propose a really simple python program which solve a quantik position.

The python program named easy_quantik_solve.py is the main file of this repository. To make it work you need to download the database named solve.db, put it in the same folder as your python file and run the python file. To find the best move of a position your need to run solution(board, player) where player is a one-letter string ('W' for white and 'B' for black) and the board is a list of list [['00', '00', '00', '00'], ['00', '00', '00', '00'], ['00', '00', '00', '00'], ['00', '00', '00', '00']]. Where you replace the occupied squares by the name of the piece ('K' for Cube, 'C' for Cylinder, 'S' for sphere and 'P' for pyramid) followed by the letter of the player. 

Since you may be in a loosing position the program will give you the last move you can play, try to play another sneaky move to trap your opponent. 

