from flask import Flask, request, jsonify
import os
import numpy as np
from engine import Environment, AgentEval
from utils.board_converter import board_to_array, array_to_board

app = Flask(__name__)

# Global variable to store the path to value function files
sv_path = ''  # Path to the value function files

def get_next_action(env, symbol='x', sv_path=''):
    """Get the next action for the given player using the existing engine logic"""
    try:
        vx_val = np.load(os.path.join(sv_path, 'vx.npy'))
        vo_val = np.load(os.path.join(sv_path, 'vo.npy'))
        x_agent = AgentEval(env.x, vx_val)
        o_agent = AgentEval(env.o, vo_val)
        if symbol.lower() == 'x':
            return x_agent.take_action(env)
        else:
            return o_agent.take_action(env)
    except Exception as e:
        raise Exception(f"Error loading value functions: {str(e)}")

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "message": "Tic-Tac-Toe API is running"})

@app.route('/move', methods=['POST'])
def make_move():
    """Make a move based on current board state and player turn using the existing engine"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        board = data.get('board')
        player = data.get('player')
        
        if not board:
            return jsonify({"error": "Board state is required"}), 400
        
        if not player:
            return jsonify({"error": "Player turn is required"}), 400
        
        if player.upper() not in ['X', 'O']:
            return jsonify({"error": "Player must be 'X' or 'O'"}), 400
        
        # Validate board structure
        if not isinstance(board, list) or len(board) != 3:
            return jsonify({"error": "Board must be a 3x3 array"}), 400
        
        for row in board:
            if not isinstance(row, list) or len(row) != 3:
                return jsonify({"error": "Each row must be a list of 3 elements"}), 400
        
        # Convert board to numpy array for the engine
        try:
            board_array = board_to_array(board)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        
        # Create environment and set state using the existing engine
        env = Environment()
        env.set_state(board_array)
        
        # Check if game is already over using the existing engine logic
        if env.game_over():
            winner = None
            if env.winner == env.x:
                winner = 'X'
            elif env.winner == env.o:
                winner = 'O'
            
            return jsonify({
                "error": "Game is already over",
                "game_state": {
                    "is_over": True,
                    "winner": winner,
                    "is_draw": env.is_draw()
                }
            }), 400
        
        # Check if there are any valid moves using the existing engine logic
        valid_moves = []
        for i in range(3):
            for j in range(3):
                if env.is_empty(i, j):
                    valid_moves.append([i, j])
        
        if not valid_moves:
            return jsonify({
                "error": "No valid moves available",
                "game_state": {
                    "is_over": True,
                    "winner": None,
                    "is_draw": True
                }
            }), 400
        
        # Get the best move using the existing engine logic
        try:
            best_move = get_next_action(env, symbol=player.lower(), sv_path=sv_path)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        
        # The engine already updates the board with the move, so we get the updated state
        # Check game state after the move using the existing engine logic
        game_over = env.game_over()
        winner = None
        if env.winner == env.x:
            winner = 'X'
        elif env.winner == env.o:
            winner = 'O'
        
        # Convert back to board representation for API response
        updated_board = array_to_board(env.board)
        
        return jsonify({
            "move": {
                "row": best_move[0],
                "col": best_move[1]
            },
            "board": updated_board,
            "game_state": {
                "is_over": game_over,
                "winner": winner,
                "is_draw": env.is_draw()
            }
        })
        
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/game-state', methods=['POST'])
def check_game_state():
    """Check the current game state using the existing engine"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        board = data.get('board')
        
        if not board:
            return jsonify({"error": "Board state is required"}), 400
        
        # Validate board structure
        if not isinstance(board, list) or len(board) != 3:
            return jsonify({"error": "Board must be a 3x3 array"}), 400
        
        for row in board:
            if not isinstance(row, list) or len(row) != 3:
                return jsonify({"error": "Each row must be a list of 3 elements"}), 400
        
        # Convert board to numpy array for the engine
        try:
            board_array = board_to_array(board)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        
        # Create environment and set state using the existing engine
        env = Environment()
        env.set_state(board_array)
        
        # Check game state using the existing engine logic
        game_over = env.game_over()
        winner = None
        if env.winner == env.x:
            winner = 'X'
        elif env.winner == env.o:
            winner = 'O'
        
        return jsonify({
            "game_state": {
                "is_over": game_over,
                "winner": winner,
                "is_draw": env.is_draw()
            },
            "board": board
        })
        
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/reset', methods=['POST'])
def reset_game():
    """Reset the game to initial state using the existing engine"""
    try:
        # Create a fresh environment using the existing engine
        env = Environment()
        
        return jsonify({
            "message": "Game reset successfully",
            "board": array_to_board(env.board),
            "game_state": {
                "is_over": False,
                "winner": None,
                "is_draw": False
            }
        })
        
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/configure', methods=['POST'])
def configure_path():
    """Configure the path to value function files"""
    global sv_path
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        path = data.get('path', '')
        
        # Validate that the path exists and contains required files
        if path:
            vx_path = os.path.join(path, 'vx.npy')
            vo_path = os.path.join(path, 'vo.npy')
            
            if not os.path.exists(vx_path):
                return jsonify({"error": f"vx.npy not found at {vx_path}"}), 400
            
            if not os.path.exists(vo_path):
                return jsonify({"error": f"vo.npy not found at {vo_path}"}), 400
        
        sv_path = path
        
        return jsonify({
            "message": "Path configured successfully",
            "path": sv_path
        })
        
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

if __name__ == '__main__':
    print("Tic-Tac-Toe API Server Starting...")
    print("Available endpoints:")
    print("  POST /move - Make a move")
    print("  POST /game-state - Check game state")
    print("  POST /reset - Reset the game")
    print("  POST /configure - Configure value function path")
    print("  GET /health - Health check")
    print("\nNote: Configure the path to vx.npy and vo.npy files using /configure endpoint")
    
    app.run(debug=True, host='0.0.0.0', port=5000) 