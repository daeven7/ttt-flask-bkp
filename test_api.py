import json
import subprocess
import sys
import time

def test_api_with_curl():
    """Test the API using curl commands"""
    base_url = "http://localhost:5000"
    
    print("Tic-Tac-Toe API Test Suite")
    print("=" * 40)
    
    # Test health check
    print("Testing health check...")
    try:
        result = subprocess.run(['curl', '-s', f'{base_url}/health'], 
                              capture_output=True, text=True)
        print(f"Status: {result.returncode}")
        print(f"Response: {result.stdout}")
    except FileNotFoundError:
        print("curl not found. Please install curl or test manually.")
        return
    
    # Test configure
    print("\nConfiguring value function path...")
    try:
        result = subprocess.run([
            'curl', '-s', '-X', 'POST', f'{base_url}/configure',
            '-H', 'Content-Type: application/json',
            '-d', '{"path": "."}'
        ], capture_output=True, text=True)
        print(f"Status: {result.returncode}")
        print(f"Response: {result.stdout}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test game state
    print("\nTesting game state check...")
    board_data = '{"board": [["X", "O", ""], ["", "X", ""], ["O", "", ""]]}'
    try:
        result = subprocess.run([
            'curl', '-s', '-X', 'POST', f'{base_url}/game-state',
            '-H', 'Content-Type: application/json',
            '-d', board_data
        ], capture_output=True, text=True)
        print(f"Status: {result.returncode}")
        print(f"Response: {result.stdout}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test make move
    print("\nTesting make move...")
    move_data = '{"board": [["X", "O", ""], ["", "X", ""], ["O", "", ""]], "player": "O"}'
    try:
        result = subprocess.run([
            'curl', '-s', '-X', 'POST', f'{base_url}/move',
            '-H', 'Content-Type: application/json',
            '-d', move_data
        ], capture_output=True, text=True)
        print(f"Status: {result.returncode}")
        print(f"Response: {result.stdout}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test reset
    print("\nTesting game reset...")
    try:
        result = subprocess.run([
            'curl', '-s', '-X', 'POST', f'{base_url}/reset'
        ], capture_output=True, text=True)
        print(f"Status: {result.returncode}")
        print(f"Response: {result.stdout}")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\nAll tests completed!")

def print_manual_test_instructions():
    """Print manual test instructions"""
    print("\nManual Test Instructions:")
    print("1. Start the Flask server: python app.py")
    print("2. Use curl or any HTTP client to test the endpoints:")
    print()
    print("Health check:")
    print("curl http://localhost:5000/health")
    print()
    print("Configure path:")
    print('curl -X POST http://localhost:5000/configure -H "Content-Type: application/json" -d \'{"path": "."}\'')
    print()
    print("Make a move:")
    print('curl -X POST http://localhost:5000/move -H "Content-Type: application/json" -d \'{"board": [["X", "O", ""], ["", "X", ""], ["O", "", ""]], "player": "O"}\'')
    print()
    print("Check game state:")
    print('curl -X POST http://localhost:5000/game-state -H "Content-Type: application/json" -d \'{"board": [["X", "O", "X"], ["O", "X", "O"], ["X", "O", "X"]]}\'')
    print()
    print("Reset game:")
    print("curl -X POST http://localhost:5000/reset")

if __name__ == "__main__":
    try:
        test_api_with_curl()
    except Exception as e:
        print(f"Error running tests: {e}")
        print_manual_test_instructions() 