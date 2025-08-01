# Tic-Tac-Toe Flask API

A REST API for playing Tic-Tac-Toe using an AI engine. The API provides endpoints for making moves, checking game state, and resetting the game.

## Features

- **AI-powered moves**: Uses your existing trained value functions to make optimal moves
- **Stateless design**: Each request is independent, no server-side game state
- **Input validation**: Comprehensive validation of board states and player turns
- **Error handling**: Proper error responses for invalid inputs and edge cases
- **Minimal dependencies**: Only Flask and numpy required

## Setup

### Prerequisites

- Python 3.7+
- `vx.npy` and `vo.npy` files (your existing trained value functions)

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure your `vx.npy` and `vo.npy` files are in the project directory or configure the path using the `/configure` endpoint.

3. Start the Flask server:
```bash
python app.py
```

The server will start on `http://localhost:5000`

## API Endpoints

### 1. Health Check
**GET** `/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "message": "Tic-Tac-Toe API is running"
}
```

### 2. Configure Path
**POST** `/configure`

Configure the path to value function files.

**Request Body:**
```json
{
  "path": "/path/to/value/functions"
}
```

**Response:**
```json
{
  "message": "Path configured successfully",
  "path": "/path/to/value/functions"
}
```

### 3. Make a Move
**POST** `/move`

Make a move based on the current board state and player turn.

**Request Body:**
```json
{
  "board": [
    ["X", "O", ""],
    ["", "X", ""],
    ["O", "", ""]
  ],
  "player": "O"
}
```

**Response:**
```json
{
  "move": {
    "row": 1,
    "col": 2
  },
  "board": [
    ["X", "O", ""],
    ["", "X", "O"],
    ["O", "", ""]
  ],
  "game_state": {
    "is_over": false,
    "winner": null,
    "is_draw": false
  }
}
```

### 4. Check Game State
**POST** `/game-state`

Check the current state of the game (win, draw, or ongoing).

**Request Body:**
```json
{
  "board": [
    ["X", "O", "X"],
    ["O", "X", "O"],
    ["X", "O", "X"]
  ]
}
```

**Response:**
```json
{
  "game_state": {
    "is_over": true,
    "winner": null,
    "is_draw": true
  },
  "board": [
    ["X", "O", "X"],
    ["O", "X", "O"],
    ["X", "O", "X"]
  ]
}
```

### 5. Reset Game
**POST** `/reset`

Reset the game to initial state.

**Response:**
```json
{
  "message": "Game reset successfully",
  "board": [
    ["", "", ""],
    ["", "", ""],
    ["", "", ""]
  ],
  "game_state": {
    "is_over": false,
    "winner": null,
    "is_draw": false
  }
}
```

## Board Representation

The board is represented as a 3x3 array where:
- `"X"` represents player X's move
- `"O"` represents player O's move  
- `""` or `null` represents an empty cell

## Error Handling

The API returns appropriate HTTP status codes and error messages:

- **400 Bad Request**: Invalid input data
- **500 Internal Server Error**: Server-side errors

Example error response:
```json
{
  "error": "Player must be 'X' or 'O'"
}
```

## Testing

Run the test suite to verify the API functionality:

```bash
python test_api.py
```

The test script uses curl commands to test the endpoints. Make sure the Flask server is running before executing the tests.

If curl is not available, the script will provide manual test instructions.

## Example Usage

### Using curl

1. Configure the path:
```bash
curl -X POST http://localhost:5000/configure \
  -H "Content-Type: application/json" \
  -d '{"path": "."}'
```

2. Make a move:
```bash
curl -X POST http://localhost:5000/move \
  -H "Content-Type: application/json" \
  -d '{
    "board": [
      ["X", "O", ""],
      ["", "X", ""],
      ["O", "", ""]
    ],
    "player": "O"
  }'
```

### Using Python requests

```python
import requests

# Make a move
response = requests.post('http://localhost:5000/move', json={
    'board': [
        ['X', 'O', ''],
        ['', 'X', ''],
        ['O', '', '']
    ],
    'player': 'O'
})

result = response.json()
print(f"Best move: {result['move']}")
print(f"Updated board: {result['board']}")
```

## Notes

- The API is stateless - each request should include the complete board state
- The API uses your existing engine logic without modification
- The engine uses your trained value functions (`vx.npy` and `vo.npy`) to determine optimal moves
- Configure the path to value function files before making moves
- The API handles edge cases like full boards, invalid moves, and terminal states 