from sympy.combinatorics import Permutation, PermutationGroup
from itertools import permutations
import os
import sqlite3


NAME = "solver.bd"
DOSSIER_SCRIPT = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(DOSSIER_SCRIPT, NAME)

board = [['00', '00', '00', '00'], ['00', '00', '00', '00'], ['00', '00', '00', '00'], ['00', '00', '00', '00']]

def solution(board, player) :

    joueur = en_to_fr(player) #joueur mean player in french
    plateau = apply_func(board, en_to_fr)
    pieces = give_pieces(plateau)
    if number_pieces(plateau) >= 6 :
        (score, (piece, i, j)) = minimax_with_alpha_beta(plateau,pieces,joueur)
        if score == 100 :
            winner = 'B'
        else :
            winner = 'N'
        return explicitation(fr_to_en(winner)), piece_name(piece), i, j

    num_board, p_bo, p_pi = equivalent_board(plateau)
    id_bo = num_board + joueur

    players = ['W', 'B']

    if players[number_pieces(plateau)%2] == player :
        with sqlite3.connect(DB_PATH) as conn:
            (piece, i, j, winner) = conn.execute(
                "SELECT piece, i, j, winner FROM coups WHERE position = ?", (id_bo,)
            ).fetchone()
            new_piece = number_to_piece(str(revert_perm(p_pi)[piece_to_number(piece)]))
            num_case = 4 *i + j
            new_num_case = revert_perm(p_bo)[num_case]
            i,j = new_num_case//4, new_num_case%4
            return explicitation(fr_to_en(winner)), piece_name(new_piece), i, j
    else : #if black begun
        color, move, i, j = solution(apply_func(board, change_player_en), change_player_en(player))
        return change_explicit_player_en(color), move, i, j


'''short and helpful functions'''

def apply_func(init_board, func) :
    return [[init_board[i][j][0] + func(init_board[i][j][1]) for j in range(4)] for i in range(4)]


def change_player(player) :
    if player == "N" :
        return "B"
    if player == 'B' :
        return "N"
    if player == '0' :
        return '0'


def change_player_en(player) :
    if player == 'W' :
        return "B"
    if player == 'B' :
        return "W"
    if player == '0' :
        return '0'

def change_explicit_player_en(player) :
    if player == 'Black' :
        return 'White'
    else :
        return 'Black'


def explicitation(color) :
    if color == 'B' :
        return 'Black'
    elif color == 'W' :
        return 'White'


def piece_name(str) : 
    if str == 'K' : 
        return 'Cube'
    elif str == 'P' : 
        return 'Pyramid'
    elif str == 'S' : 
        return 'Sphere'
    elif str == 'C' :
        return 'Cylinder'


def fr_to_en(str) :
    if str == 'B' :
        return 'W'
    if str == 'N' :
        return 'B'
    if str == '0' :
        return '0'


def en_to_fr(str) :
    if str == 'W':
        return 'B'
    if str == 'B' :
        return 'N'
    if str == '0' :
        return '0'


def give_pieces(board) :
    pieces = create_pieces()
    for i in range(4) :
        for j in range(4) :
            if board[i][j] != '00':
                pieces[board[i][j]] -= 1
    return pieces


def create_pieces() :
    pieces = {"KB":2, "KN":2, "PB":2, "PN":2, "CB":2, "CN":2, "SB":2, "SN":2}
    return pieces


def number_pieces(board) :
    nb = 0
    for i in range(4) :
        for j in range(4) :
            if board[i][j] != '00':
                nb += 1
    return nb


'''symplify board with symetries'''

def equivalent_board(board):
    board_num = board_to_number(board)
    best_num = ""
    best_perm_places = None
    best_perm_pieces = None

    for p, p_inv in board_permutations():         
        num_pl = rearrange_board(p_inv, board_num)
        for q, q_inv in pieces_permutations():
            num = rearrange_pieces(q, num_pl)
            if num > best_num:
                best_num = num
                best_perm_places = p
                best_perm_pieces = q

    return best_num, best_perm_places, best_perm_pieces

def rearrange_board(opposite_permutation, board_number) :
    new = ""
    for i in range(16) :
        new += board_number[2 * opposite_permutation[i]]
        new += board_number[2 * opposite_permutation[i] +1]
    return new

def rearrange_pieces(p, board_number) :
    new = ""
    for i in range(16) :
        new += str(p[int(board_number[2*i])])
        new += board_number[2*i +1]
    return new


def board_to_number(board):
    num = ""
    for i in range(4) :
        for j in range(4) :
            if str(board[i][j]) == "00" :
                num += "00"
            else :
                (piece, player) = str(board[i][j])
                num += str(piece_to_number(piece)) + str(player_to_number(player))
    return num

def board_permutations() :
    rotation = Permutation(0,12,15,3)(1,8,14,7)(2,4,13,11)(5,9,10,6)
    ht_flip = Permutation(0,4)(1,5)(2,6)(3,7)
    hb_flip = Permutation(8,12)(9,13)(10,14)(11,15)
    h_swap = Permutation(0,8)(1,9)(2,10)(3,11)(4,12)(5,13)(6,14)(7,15)
    vl_flip = Permutation(0,1)(4,5)(8,9)(12,13)
    vr_flip = Permutation(2,3)(6,7)(10,11)(14,15)
    v_swap = Permutation(0,2)(4,6)(8,10)(12,14)(1,3)(5,7)(9,11)(13,15)

    p = PermutationGroup(rotation, ht_flip, hb_flip, h_swap, vl_flip, vr_flip, v_swap)
    permutations = [] 

    for g in p.generate() :
        result = [0 for _ in range(16)]
        for i in range(16) :
            result[i] = g(i)
        permutations.append((result, revert_perm(result)))
    return permutations


def pieces_permutations() :
    L = [[0, *p] for p in permutations(range(1, 5))]
    perm = []
    for e in L :
        perm.append((e, revert_perm(e)))
    return perm


def piece_to_number(piece) :
    if piece == 'K' :
        return 4
    if piece == 'C' :
        return 1
    if piece == 'P' :
        return 2
    if piece == 'S' :
        return 3
    return 0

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

def player_to_number(joueur) :
    if joueur == 'B' :
        return 1
    else :
        return 2

def revert_perm(p) :
    size = len(p)
    L = [i for i in range(size)]
    identity = [i for i in range(size)]
    while True :
        L2 = [0] * size
        for j in range(size) :
            L2[j] = p[L[j]]
        if L2 == identity :
            return L
        L = L2




'''solving when position is advanced'''


def minimax_with_alpha_beta(board, pieces, player, alpha=float("-inf"), beta=float("inf")):
    if winning_board(board):
        return 100 * val(change_player(player)), ('K', -1, -1)
    L = possible_moves(board, pieces, player)
    if len(L) == 0:
        return 100 * val(change_player(player)), ('K', -1, -1)
    if player == "B":
        best = float("-inf")
        best_move = ('K', -1, -1)
        for (p, i, j) in L:
            board_move = [ligne[:] for ligne in board]
            copy_pieces = pieces.copy()
            board_move[i][j] = p + player
            copy_pieces[p + player] -= 1
            score, move = minimax_with_alpha_beta(board_move, copy_pieces, change_player(player),alpha, beta)
            if score > best:
                best = score
                best_move = (p, i, j)
            alpha = max(alpha, best)
            if alpha >= beta:
                break
        return best, best_move
    else:
        best=float("inf")
        best_move = ('K', -1, -1)
        for (p, i, j) in L:
            board_move = [ligne[:] for ligne in board]
            copy_pieces = pieces.copy()
            board_move[i][j] = p + player
            copy_pieces[p + player] -= 1
            score, move = minimax_with_alpha_beta(board_move, copy_pieces, change_player(player),alpha, beta)
            if score < best:
                best = score
                best_move = (p, i, j)
            beta= min(beta, best)
            if alpha >= beta:
                break
        return best, best_move


CONFIGURATIONS = (
    [[(i, j) for j in range(4)] for i in range(4)] +
    [[(i, j) for i in range(4)] for j in range(4)] +
    [[(i, j), (i, j+1), (i+1, j), (i+1, j+1)] for i in (0, 2) for j in (0, 2)]
    )
def winning_board(board) :
    for L in CONFIGURATIONS:
        present = set()
        for i, j in L:
            piece = board[i][j]
            if piece != "00":
                present.add(piece[0])
        if len(present) == 4:
            return True
    return False


def val(player):
    if player=='B':
        return 1
    return -1


def possible_moves(board, pieces, player):
    L = []
    free_space = []
    for i in range(4):
        for j in range(4):
            if board[i][j] == "00":
                free_space.append((i, j))

    for pi in ["K", "S", "C", "P"]:
        if pieces[pi + player] == 0:
            continue
        for i, j in free_space:
            if is_valid(i, j, pi, pieces, board, player):
                L.append((pi, i, j))
    return L


def is_valid(i, j, piece, pieces, board, player):
    piece_name = piece + player
    if board[i][j] != "00":
        return False
    if pieces[piece_name] == 0:
        return False

    for k in range(4):
        if board[i][k][0] == piece and board[i][k][1] != player:
            return False
        if board[k][j][0] == piece and board[k][j][1] != player:
            return False

    start_i = (i // 2) * 2
    start_j = (j // 2) * 2
    for k in range(start_i, start_i + 2):
        for l in range(start_j, start_j + 2):
            if board[k][l][0:1] == piece and board[k][l][1:2] != player:
                return False
    return True

