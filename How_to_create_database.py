'''
This document is fully in english

It explains how to create a database of all the positions of the game with less than 5pieces on board.
I think that is possible to improve speed by using classes so if you want to do it, you can do it. I don't have time to do it now.

On the database in GitHub I made some hand adjustments to make more precise move when you are loosing.
'''


import time
import copy
from sympy.combinatorics import Permutation, PermutationGroup
from itertools import permutations
import os
import sqlite3


NAME = 'solver.bd'
FILE_SCRIPT = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(FILE_SCRIPT, NAME)


'''database'''


def position_in_db(position):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT 1 FROM moves WHERE position = ?', (position,))
        return cursor.fetchone() is not None


def add_move(position, piece_to_play, i, j, winner):
    if position_in_db(position):
        return False
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            'INSERT INTO moves (position, piece, i, j, winner) VALUES (?, ?, ?, ?, ?)',
            (position, piece_to_play, i, j, winner)
        )
    return True


def backtracking_db(n) :
    levels = [set() for _ in range(n+1)]
    levels[0].add(list_to_tuple(create_board()))
    players = ['W', 'B']
    for i in range(n):
        current_player = players[i%2]
        current = levels[i]
        following = levels[i + 1]
        for parent in current:
            p = tuple_to_list(parent)
            children = children_usefull(p, give_pieces(p), current_player)
            for e in children:
                following.add(list_to_tuple(e))

    set_pos = levels[-1] #set of tuples
    player = players[n%2]

    for parent in set_pos:

        bo_par = tuple_to_list(parent)
        children = children_tuple(bo_par, give_pieces(bo_par), player) # list of lists
        num_bo_par = board_to_equivalent(parent)[0]
        id_bo_par = num_bo_par + player

        for c in children :

            num_bo_enf = board_to_equivalent(c)
            id_bo_enf = num_bo_enf + change_player(player)

            if position_in_db(id_bo_enf) :
                with sqlite3.connect(DB_PATH) as conn:
                    (winner,) =  conn.execute(
                        'SELECT winner FROM moves WHERE position = ?',(id_bo_enf,)
                    ).fetchone()
                    if winner == player :
                        i, j, piece = difference(bo_par, c)
                        add_move(id_bo_par, piece[0], i, j, player)
                        break
                if c == children[-1] :
                    i,j,piece = difference(bo_par, c)
                    add_move(id_bo_par, piece[0], i, j, change_player(player))
            else :
                print('position not found', id_bo_enf, id_bo_par, bo_par, c) #normaly never printed
    print(f'stage{n} added with the backtracking method')


def fill_db(n) : # only boards with n pieces
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS moves (
                position TEXT NOT NULL PRIMARY KEY,
                piece TEXT NOT NULL,
                i INTEGER ,
                j INTEGER,
                winner TEXT NOT NULL
            )
        ''')
    levels = [set() for _ in range(n+1)]
    levels[0].add(list_to_tuple(create_board()))
    players = ['W', 'B']
    for i in range(n):
        player = players[i % 2]
        current = levels[i]
        following = levels[i + 1]
        for parent in current:
            board = tuple_to_list(parent)
            children = children_usefull(board, give_pieces(board), player) # i have to check this out 
            for c in children:
                following.add(list_to_tuple(c))

    for pos_tuple in levels[-1] :
        bo = tuple_to_list(pos_tuple)
        pi = give_pieces(bo)
        if n %2 == 0 :
            player = 'W'
        else :
            player = 'B'
        (eval, (piece, i, j)) = minimax(bo, pi, player)
        id_pos = board_to_number(bo) + player
        if eval == 100 :
            winner = 'W'
        else :
            winner = 'B'
        if not position_in_db(id_pos) : 
            add_move(id_pos, piece, i, j, winner)
    print(f'stage{n} added with the fill_db method')


def piece_to_number(piece) :
    if piece == 'K' :
        return 4
    if piece == 'C' :
        return 1
    if piece == 'P' :
        return 2
    if piece == 'S' :
        return 3
    return 0 # if piece = '0'


def number_to_piece(num) :
    if num == '4' :
        return 'K'
    if num == '1' :
        return 'C'
    if num == '2' :
        return 'P'
    if num == '3' :
        return 'S'
    return '0'


def player_to_number(player) :
    if player == 'W' :
        return 1
    if player == 'B' :
        return 2
    return 0 # if player = '0'


def number_to_player(num) :
    if num == '1' :
        return 'W'
    if num == '2' :
        return 'B'
    return '0'


def board_to_number(board):
    num = ''
    for i in range(4) :
        for j in range(4) :
            if str(board[i][j]) == '00' :
                num += '00'
            else :
                (piece, player) = str(board[i][j])
                num += str(piece_to_number(piece)) + str(player_to_number(player))
    return num


def number_to_board(num) :
    L = [['00' for _ in range(4)]for _ in range(4)]
    for i in range(4) :
        for j in range(4) :
            n = 4*i +j
            L[i][j] = number_to_piece(num[2*n]) + number_to_player(num[2*n +1])
    return L

def rearrange_bo(perm_inv, bo_num) :
    new = ''
    for i in range(16) :
        new += bo_num[2 * perm_inv[i]]
        new += bo_num[2 * perm_inv[i] +1]
    return new

def rearrange_pi(p, bo_num) :
    new = ''
    for i in range(16) :
        new += str(p[int(bo_num[2*i])])
        new += bo_num[2*i +1]
    return new

def permutations_bo() :
    rotation = Permutation(0,12,15,3)(1,8,14,7)(2,4,13,11)(5,9,10,6)
    ht_flip = Permutation(0,4)(1,5)(2,6)(3,7)
    hb_flip = Permutation(8,12)(9,13)(10,14)(11,15)
    h_swap = Permutation(0,8)(1,9)(2,10)(3,11)(4,12)(5,13)(6,14)(7,15)
    vl_flip = Permutation(0,1)(4,5)(8,9)(12,13)
    vr_flip = Permutation(2,3)(6,7)(10,11)(14,15)
    v_swap = Permutation(0,2)(4,6)(8,10)(12,14)(1,3)(5,7)(9,11)(13,15)

    P = PermutationGroup(rotation, ht_flip, hb_flip, h_swap, vl_flip, vr_flip, v_swap)
    permutations = [] # list of lists

    for g in P.generate() :
        result = [0 for _ in range(16)]
        for i in range(16) :
            result[i] = g(i)
        permutations.append((result, reverse_perm(result)))
    return permutations


def permutation_pi() :
    L = [[0, *p] for p in permutations(range(1, 5))]
    perm = []
    for e in L :
        perm.append((e, reverse_perm(e)))
    return perm


def reverse_perm(p) : # only for lists
    taille = len(p)
    L = [i for i in range(taille)]
    identite = [i for i in range(taille)]
    while True :
        L2 = [0] * taille
        for j in range(taille) :
            L2[j] = p[L[j]]
        if L2 == identite :
            return L
        L = L2


def board_to_equivalent(board):
    board_num = board_to_number(board)
    best_num = ''

    for p, p_inv in permutations_bo():        
        num_bo = rearrange_bo(p_inv, board_num)
        for q, q_inv in permutation_pi():
            num = rearrange_pi(q, num_bo)
            if num > best_num:
                best_num = num

    return best_num


def children_usefull(board, pieces, player : str) :
    cps_poss = moves_possibles(board, pieces, player)
    children = set()
    for (piece, i, j) in cps_poss :
        new_board = copy.deepcopy(board)
        new_board[i][j] = piece + player
        children.add(board_to_equivalent(new_board))
    L = []
    for e in children :
        L.append(number_to_board(e))
    return L


def children_tuple(board, pieces, player : str) :
    cps_poss = moves_possibles(board, pieces, player)
    children = []
    for (piece, i, j) in cps_poss :
        new_board = copy.deepcopy(board)
        new_board[i][j] = piece + player
        children.append(list_to_tuple(new_board))
    return children


def give_pieces(board) :
    pieces = create_pieces()
    for i in range(4) :
        for j in range(4) :
            if board[i][j] != '00':
                pieces[board[i][j]] -= 1
    return pieces


def number_pieces(board) :
    nb = 0
    for i in range(4) :
        for j in range(4) :
            if board[i][j] != '00':
                nb += 1
    return nb


def tuple_to_list(board_tuple) :
    board = create_board()
    for i in range(4) :
        for j in range(4) :
            board[i][j] = board_tuple[i][j]
    return board


def list_to_tuple(board): 
    return tuple(tuple(ligne) for ligne in board)


def difference(pl1, pl2) :
    i, j= 0, 0
    for k in range(4) :
        for l in range(4) :
            if pl1[k][l] != pl2[k][l] :
                (i,j) = (k,l)
    return (i,j,pl2[i][j])


def create_board() :
    P = []
    for i in range(4) :
        P.append(['00','00','00','00'])
    return P


def create_pieces() :
    pieces = {'KW':2, 'KB':2, 'PW':2, 'PB':2, 'CW':2, 'CB':2, 'SW':2, 'SB':2}
    return pieces


def is_valid(i, j, piece, pieces, board, player):
    nom_piece = piece + player
    if board[i][j] != '00':
        return False
    if pieces[nom_piece] == 0:
        return False
    # verification for rows and columns
    for k in range(4):
        if board[i][k][0] == piece and board[i][k][1] != player:
            return False
        if board[k][j][0] == piece and board[k][j][1] != player:
            return False
        
    #verification for regions
    start_i = (i // 2) * 2
    start_j = (j // 2) * 2
    for k in range(start_i, start_i + 2):
        for l in range(start_j, start_j + 2):
            if board[k][l][0:1] == piece and board[k][l][1:2] != player:
                return False
    return True


CONFIGURATIONS = ([[(i, j) for j in range(4)] for i in range(4)] +
[[(i, j) for i in range(4)] for j in range(4)] +
[[(i, j), (i, j+1), (i+1, j), (i+1, j+1)] for i in (0, 2) for j in (0, 2)])
def board_gagnant(board) :
    for L in CONFIGURATIONS:
        presentes = set()
        for i, j in L:
            piece = board[i][j]
            if piece != '00':
                presentes.add(piece[0])
        if len(presentes) == 4:
            return True
    return False


def moves_possibles(board, pieces, player):
    L = []

    free_squares = []
    for i in range(4):
        for j in range(4):
            if board[i][j] == '00':
                free_squares.append((i, j))

    for pi in ['K', 'S', 'C', 'P']:
        if pieces[pi + player] == 0:
            continue
        for i, j in free_squares:
            if is_valid(i, j, pi, pieces, board, player):
                L.append((pi, i, j))
    return L


def change_player(player) :
    if player == 'B' :
        return 'W'
    return 'B'


def val(player):
    if player=='W':
        return 1
    return -1


def minimax(board, pieces, player, alpha=float('-inf'), beta=float('inf')):
    if board_gagnant(board):
        return 100 * val(change_player(player)), ('K', -1, -1)
    L = moves_possibles(board, pieces, player)
    if len(L) == 0:
        return 100 * val(change_player(player)), ('K', -1, -1)
    if player == 'W':
        best = float('-inf')
        best_move = ('K', -1, -1)
        for (p, i, j) in L:
            Pmove = [ligne[:] for ligne in board]
            pieces_copie = pieces.copy()
            Pmove[i][j] = p + player
            pieces_copie[p + player] -= 1
            score, move = minimax(Pmove, pieces_copie, change_player(player),alpha, beta)
            if score > best:
                best = score
                best_move = (p, i, j)
            alpha = max(alpha, best)
            if alpha >= beta:
                break
        return best, best_move
    else:
        best=float('inf')
        best_move = ('K', -1, -1)
        for (p, i, j) in L:
            Pmove = [ligne[:] for ligne in board]
            pieces_copie = pieces.copy()
            Pmove[i][j] = p + player
            pieces_copie[p + player] -= 1
            score, move = minimax(Pmove, pieces_copie, change_player(player),alpha, beta)
            if score < best:
                best = score
                best_move = (p, i, j)
            beta= min(beta, best)
            if alpha >= beta:
                break
        return best, best_move


'''just for fun/information'''


def number_of_boards(n) : #give the real number of boards with n pieces
    levels = [set() for _ in range(n)]
    levels[0].add(list_to_tuple(create_board()))
    players = ['W', 'B']
    start = time.perf_counter()
    for i in range(n):
        player = players[i%2]
        current = levels[i]
        following = levels[i + 1]
        for parent in current:
            p = tuple_to_list(parent)
            children = children_usefull(p, give_pieces(p), player)
            for e in children:
                following.add(list_to_tuple(e))
        print(f'len(L{i + 1}) = {len(following)}, temps : {time.perf_counter() - start}')
    return True


#len(L1) = 1, temps : 3.5109882010001456
#len(L2) = 7, temps : 5.253368065998075
#len(L3) = 70, temps : 15.877459166993503
#len(L4) = 905, temps : 139.45152818599308
#len(L5) = 7201, temps : 1233.774002466991
#send me a message if you have the patience to run it further


if __name__ == '__main__' :
    fill_db(5) #on the first 10min it will do nothing but computing the positions it has to evaluate
    backtracking_db(4)
    backtracking_db(3)
    backtracking_db(2)
    backtracking_db(1)
    backtracking_db(0)
#this took to me approximatly 10hours
