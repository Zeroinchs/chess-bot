import random
import sys
import time

import chess
import chess.engine

ELO = 1500  # the rating of the player the bot imitates

COMMAND = [sys.executable, "-m", "maia3.uci", "--model", "maia3-5m",
           "--use-uci-history", "--elo", str(ELO),
           "--device", "cpu", "--no-use-amp"]


def think(board):
    """Pause like a person: quick in the opening and on forced moves."""
    if board.legal_moves.count() == 1 or board.fullmove_number <= 5:
        time.sleep(random.uniform(0.5, 2))
    else:
        time.sleep(random.uniform(2, 7))


def play(engine):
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
            think(board)
            move = engine.play(board, chess.engine.Limit(nodes=1)).move
            print("Bot plays", board.san(move))
            board.push(move)
    print(f"\n{board}\nResult: {board.result()}")


def main():
    print("Loading the model (the first run downloads it)...")
    engine = chess.engine.SimpleEngine.popen_uci(COMMAND, timeout=600)
    try:
        # Sample from likely human moves so games aren't identical
        engine.configure({"Temperature": 0.8, "TopP": 0.95})
        play(engine)
    finally:
        engine.quit()


if __name__ == "__main__":
    main()
