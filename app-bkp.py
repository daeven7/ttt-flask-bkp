from flask import Flask, request, jsonify
import numpy as np
from engine import Environment, get_next_action

app = Flask(__name__)

@app.route('/next-move', methods=['POST'])
def next_move():
    data = request.json
    state = np.array(data['state'])  # 3x3 board
    current_player = data['player']  # 'x' or 'o'
    sv_path = data.get('sv_path', '')  # path where vx.npy & vo.npy are stored

    env = Environment()
    env.set_state(state)

    if env.ended:
        return jsonify({"error": "Game is already over"}), 400

    move = get_next_action(env, symbol=current_player, sv_path=sv_path)

    return jsonify({
        "next_move": move,
        "board": env.board.tolist(),
        "game_over": env.game_over(),
        "winner": "x" if env.winner == env.x else ("o" if env.winner == env.o else None),
        "is_draw": env.is_draw()
    })

if __name__ == '__main__':
    app.run(debug=True)
