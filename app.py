from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

player_score = 0
ai_score = 0

board = [
    ['B', 'B', 'B'],
    ['.', '.', '.'],
    ['W', 'W', 'W']
]

selected = None
valid_moves = []


def reset_board():
    global board, selected, valid_moves

    board = [
        ['B', 'B', 'B'],
        ['.', '.', '.'],
        ['W', 'W', 'W']
    ]

    selected = None
    valid_moves = []


def has_move(player):
    for r in range(3):
        for c in range(3):

            if board[r][c] != player:
                continue

            if player == 'W':
                nr = r - 1

                if nr >= 0:

                    if board[nr][c] == '.':
                        return True

                    if c > 0 and board[nr][c - 1] == 'B':
                        return True

                    if c < 2 and board[nr][c + 1] == 'B':
                        return True

            else:
                nr = r + 1

                if nr < 3:

                    if board[nr][c] == '.':
                        return True

                    if c > 0 and board[nr][c - 1] == 'W':
                        return True

                    if c < 2 and board[nr][c + 1] == 'W':
                        return True

    return False


def check_winner():

    for c in range(3):

        if board[0][c] == 'W':
            return "🏆 Player Menang!"

        if board[2][c] == 'B':
            return "🤖 AI Menang!"

    w_count = sum(row.count('W') for row in board)
    b_count = sum(row.count('B') for row in board)

    if w_count == 0:
        return "🤖 AI Menang!"

    if b_count == 0:
        return "🏆 Player Menang!"

    if not has_move('W'):
        return "🤖 AI Menang!"

    if not has_move('B'):
        return "🏆 Player Menang!"

    return None


def ai_move():

    # Prioritas makan pion lawan
    for r in range(3):
        for c in range(3):

            if board[r][c] == 'B':

                nr = r + 1

                if nr < 3:

                    if c > 0 and board[nr][c - 1] == 'W':

                        board[nr][c - 1] = 'B'
                        board[r][c] = '.'
                        return

                    if c < 2 and board[nr][c + 1] == 'W':

                        board[nr][c + 1] = 'B'
                        board[r][c] = '.'
                        return

    # Jika tidak bisa makan, maju
    for r in range(3):
        for c in range(3):

            if board[r][c] == 'B':

                nr = r + 1

                if nr < 3 and board[nr][c] == '.':

                    board[nr][c] = 'B'
                    board[r][c] = '.'
                    return


@app.route('/')
def home():

    winner = check_winner()

    return render_template(
        'index.html',
        board=board,
        winner=winner,
        selected=selected,
        valid_moves=valid_moves,
        player_score=player_score,
        ai_score=ai_score
    )


@app.route('/click', methods=['POST'])
def click():

    global selected
    global valid_moves

    if check_winner():
        return redirect(url_for('home'))

    row = int(request.form['row'])
    col = int(request.form['col'])

    if selected is None:

        if board[row][col] == 'W':

            selected = (row, col)

            valid_moves.clear()

            nr = row - 1

            if nr >= 0:

                if board[nr][col] == '.':
                    valid_moves.append((nr, col))

                if col > 0 and board[nr][col - 1] == 'B':
                    valid_moves.append((nr, col - 1))

                if col < 2 and board[nr][col + 1] == 'B':
                    valid_moves.append((nr, col + 1))

    else:

        sr, sc = selected

        if (row, col) in valid_moves:

            board[row][col] = 'W'
            board[sr][sc] = '.'

            if not check_winner():
                ai_move()

        selected = None
        valid_moves.clear()

    return redirect(url_for('home'))


@app.route('/reset')
def reset():

    reset_board()

    return redirect(url_for('home'))


if __name__ == "__main__":
    app.run(debug=True)