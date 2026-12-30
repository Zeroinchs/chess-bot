import math
import random
import time

import chess

DEPTH = 2          # moves ahead: higher is stronger but slower
CARELESSNESS = 35  # higher means more inaccuracies (try 10 to 100)
BLUNDER = 0.04     # chance of playing without seeing the reply

# Common openings that people play
OPENINGS = [line.split() for line in (
    "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6",
    "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6",
    "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6",
    "e4 e6 d4 d5 Nc3 Nf6",
    "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Bf5",
    "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6",
    "c4 e5 Nc3 Nf6",
    "Nf3 d5 g3 Nf6 Bg2 e6",
)]
VALUES = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
          chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0}
CENTER = {chess.D4, chess.E4, chess.D5, chess.E5}


def evaluate(board):
    """Score from the point of view of the side to move."""
    score = 0
    for square, piece in board.piece_map().items():
        value = VALUES[piece.piece_type]
        # Human habits: use the centre, develop, castle, advance pawns
        file, rank = chess.square_file(square), chess.square_rank(square)
        if piece.color == chess.BLACK:
            rank = 7 - rank
        central = 6 - int(abs(file - 3.5) + abs(rank - 3.5))
        if piece.piece_type in (chess.KNIGHT, chess.BISHOP):
            value += 8 * central - (15 if rank == 0 else 0)
        elif piece.piece_type == chess.PAWN:
            value += 5 * rank + (20 if square in CENTER else 0)
        elif piece.piece_type == chess.KING and board.fullmove_number < 30:
            value += 40 if rank == 0 and file in (1, 2, 6) else -50 * rank
        score += value if piece.color == board.turn else -value
    return score


def search(board, depth, alpha, beta):
    if board.is_checkmate():
        return -100000 - depth  # prefer faster mates
    if board.is_game_over():
        return 0
    if depth == 0:
        return quiesce(board, alpha, beta)
    for move in sorted(board.legal_moves, key=board.is_capture, reverse=True):
        board.push(move)
        score = -search(board, depth - 1, -beta, -alpha)
        board.pop()
        if score >= beta:
            return beta
        alpha = max(alpha, score)
    return alpha


def quiesce(board, alpha, beta, left=4):
    """Keep following captures so the bot doesn't stop mid-exchange."""
    score = evaluate(board)
    if score >= beta:
        return beta
    alpha = max(alpha, score)
    if left == 0:
        return alpha
    captures = sorted(board.generate_legal_captures(), reverse=True,
                      key=lambda m: board.piece_type_at(m.to_square) or 1)
    for move in captures:
        board.push(move)
        score = -quiesce(board, -beta, -alpha, left - 1)
        board.pop()
        if score >= beta:
            return beta
        alpha = max(alpha, score)
    return alpha


def book_move(board):
    """Follow a known opening if the game still matches one."""
    choices = []
    for line in OPENINGS:
        replay = chess.Board()
        for i, san in enumerate(line):
            if i == len(board.move_stack):
                if replay.board_fen() == board.board_fen():
                    choices.append(replay.parse_san(san))
                break
            replay.push_san(san)
    return random.choice(choices) if choices else None


def human_move(board, depth=DEPTH):
    move = book_move(board)
    if move:
        return move
    if random.random() < BLUNDER:
        depth = 1
    moves = list(board.legal_moves)
    scores = []
    for move in moves:
        board.push(move)
        scores.append(-search(board, depth - 1, -10**9, 10**9))
        board.pop()
    top = max(scores)
    # Good moves are likely, slightly worse ones possible, awful ones rare
    weights = [math.exp((s - top) / CARELESSNESS) for s in scores]
    return random.choices(moves, weights)[0]


def main():
    board = chess.Board()
    print("You are White. Type moves like e4, Nf3, O-O. Type quit to stop.")
    while not board.is_game_over():
        print(f"\n{board}\n")
        if board.turn == chess.WHITE:
            text = input("Your move: ").strip()
            if text == "quit":
                return
            try:
                board.push_san(text)
            except ValueError:
                print("Not a legal move, try again.")
        else:
            time.sleep(random.uniform(0.5, 3))
            move = human_move(board)
            print("Bot plays", board.san(move))
            board.push(move)
    print(f"\n{board}\nResult: {board.result()}")


if __name__ == "__main__":
    main()
