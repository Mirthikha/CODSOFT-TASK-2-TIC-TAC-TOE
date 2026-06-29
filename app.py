# app.py
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

def is_moves_left(board):
    return "" in board

def evaluate(b):
    # Rows
    for row in range(0, 9, 3):
        if b[row] == b[row+1] == b[row+2] and b[row] != "":
            return 10 if b[row] == 'O' else -10
    # Columns
    for col in range(3):
        if b[col] == b[col+3] == b[col+6] and b[col] != "":
            return 10 if b[col] == 'O' else -10
    # Diagonals
    if b[0] == b[4] == b[8] and b[0] != "":
        return 10 if b[0] == 'O' else -10
    if b[2] == b[4] == b[6] and b[2] != "":
        return 10 if b[2] == 'O' else -10
    return 0

def minimax(board, depth, is_max):
    score = evaluate(board)
    if score == 10: return score - depth
    if score == -10: return score + depth
    if not is_moves_left(board): return 0

    if is_max:
        best = -1000
        for i in range(9):
            if board[i] == "":
                board[i] = 'O'
                best = max(best, minimax(board, depth + 1, not is_max))
                board[i] = ""
        return best
    else:
        best = 1000
        for i in range(9):
            if board[i] == "":
                board[i] = 'X'
                best = min(best, minimax(board, depth + 1, not is_max))
                board[i] = ""
        return best

def find_best_move(board):
    best_val = -1000
    best_move = -1
    for i in range(9):
        if board[i] == "":
            board[i] = 'O'
            move_val = minimax(board, 0, False)
            board[i] = ""
            if move_val > best_val:
                best_move = i
                best_val = move_val
    return best_move

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/play', methods=['POST'])
def play():
    data = request.get_json()
    current_board = data.get('board')
    
    # 1. Check if the human won on their turn
    initial_score = evaluate(current_board)
    if initial_score == -10:
        return jsonify({'board': current_board, 'winner': 'X'})
    if not is_moves_left(current_board):
        return jsonify({'board': current_board, 'winner': 'Tie'})

    # 2. AI calculates its move
    ai_move = find_best_move(current_board)
    if ai_move != -1:
        current_board[ai_move] = 'O'
        
    # 3. Re-evaluate final game status strings matching JavaScript exactly
    final_score = evaluate(current_board)
    winner = None
    if final_score == 10: 
        winner = 'O'
    elif final_score == -10: 
        winner = 'X'
    elif not is_moves_left(current_board): 
        winner = 'Tie'

    return jsonify({'board': current_board, 'winner': winner})

if __name__ == '__main__':
    app.run(debug=True)