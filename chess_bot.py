import chess

DEPTH = 3  # higher is stronger but slower
VALUES = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
          chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0}
CENTER = {chess.D4, chess.E4, chess.D5, chess.E5}


def evaluate(board):
    """Score from the point of view of the side to move."""
    score = 0
    for square, piece in board.piece_map().items():
        value = VALUES[piece.piece_type]
        if square in CENTER:
            value += 20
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


def quiesce(board, alpha, beta):
    """Keep following captures so the bot doesn't stop mid-exchange."""
    score = evaluate(board)
    if score >= beta:
        return beta
    alpha = max(alpha, score)
    for move in list(board.generate_legal_captures()):
        board.push(move)
        score = -quiesce(board, -beta, -alpha)
        board.pop()
        if score >= beta:
            return beta
        alpha = max(alpha, score)
    return alpha


def best_move(board, depth=DEPTH):
    best, alpha = None, -10**9
    for move in board.legal_moves:
        board.push(move)
        score = -search(board, depth - 1, -10**9, -alpha)
        board.pop()
        if score > alpha:
            best, alpha = move, score
    return best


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
            move = best_move(board)
            print("Bot plays", board.san(move))
            board.push(move)
    print(f"\n{board}\nResult: {board.result()}")


if __name__ == "__main__":
    main()
