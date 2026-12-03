import random
import secrets

import chess
from flask import Flask, jsonify, render_template, request, session

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # En production : définir une clé fixe dans une variable d'environnement.


def get_board():
    fen = session.get("fen")
    is_960 = bool(session.get("chess960", False))
    if fen:
        try:
            return chess.Board(fen, chess960=is_960)
        except ValueError:
            pass
    return new_board("classic")


def save_board(board, mode):
    session["fen"] = board.fen()
    session["chess960"] = (mode == "960")
    session["mode"] = mode


def new_board(mode):
    if mode == "960":
        board = chess.Board.from_chess960_pos(random.randrange(960))
    else:
        board = chess.Board()
    save_board(board, mode)
    return board


def board_state(board):
    pieces = {}
    for square, piece in board.piece_map().items():
        pieces[chess.square_name(square)] = {
            "symbol": piece.unicode_symbol(),
            "color": "white" if piece.color == chess.WHITE else "black",
            "type": chess.piece_name(piece.piece_type),
        }

    outcome = board.outcome(claim_draw=True)
    if outcome:
        if outcome.winner is None:
            status = "Partie nulle."
        else:
            status = "Les Blancs gagnent !" if outcome.winner else "Les Noirs gagnent !"
    elif board.is_check():
        status = "Échec !"
    else:
        status = "Aux Blancs de jouer." if board.turn else "Aux Noirs de jouer."

    return {
        "pieces": pieces,
        "turn": "white" if board.turn else "black",
        "status": status,
        "game_over": board.is_game_over(claim_draw=True),
        "mode": session.get("mode", "classic"),
        "fen": board.fen(),
    }


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/state")
def state():
    return jsonify(board_state(get_board()))


@app.post("/api/new")
def new_game():
    data = request.get_json(silent=True) or {}
    mode = data.get("mode", "classic")
    if mode not in ("classic", "960"):
        return jsonify(error="Mode inconnu."), 400
    board = new_board(mode)
    return jsonify(board_state(board))


@app.get("/api/legal")
def legal_moves():
    board = get_board()
    try:
        origin = chess.parse_square(request.args.get("from", ""))
    except ValueError:
        return jsonify(targets=[])
    targets = sorted({chess.square_name(m.to_square) for m in board.legal_moves if m.from_square == origin})
    return jsonify(targets=targets)


@app.post("/api/move")
def move():
    data = request.get_json(silent=True) or {}
    try:
        origin = chess.parse_square(data["from"])
        destination = chess.parse_square(data["to"])
    except (KeyError, ValueError, TypeError):
        return jsonify(error="Déplacement invalide."), 400

    board = get_board()
    if board.is_game_over(claim_draw=True):
        return jsonify(error="La partie est terminée."), 400

    candidates = [
        m for m in board.legal_moves
        if m.from_square == origin and m.to_square == destination
    ]
    if not candidates:
        return jsonify(error="Ce déplacement n'est pas autorisé."), 400

    # Promotion automatique en dame si plusieurs promotions sont possibles.
    chosen = next((m for m in candidates if m.promotion == chess.QUEEN), candidates[0])
    board.push(chosen)
    save_board(board, session.get("mode", "classic"))
    return jsonify(board_state(board))


@app.post("/api/cheat")
def cheat():
    board = get_board()
    if board.is_game_over(claim_draw=True):
        return jsonify(error="La partie est terminée."), 400

    pawns = [
        square for square, piece in board.piece_map().items()
        if piece.piece_type == chess.PAWN and piece.color == board.turn
    ]
    if not pawns:
        return jsonify(error="Aucun pion disponible pour le joueur actuel."), 400

    square = random.choice(pawns)
    color = board.turn
    board.remove_piece_at(square)
    board.set_piece_at(square, chess.Piece(chess.QUEEN, color))
    board.clear_stack()
    save_board(board, session.get("mode", "classic"))
    result = board_state(board)
    result["message"] = f"Triche activée : le pion en {chess.square_name(square)} est devenu une dame !"
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
