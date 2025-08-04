import pygame
import sys
import os

pygame.init()
WIDTH = 600
HEIGHT = 600
SQUARE_SIZE = HEIGHT // 8
FPS = 30
WHITE = (255, 255, 255)
BLUE = (135, 206, 235)
GREEN = (0, 255, 0)

RED = (255, 0, 0)
BLACK = (0, 0, 0)

window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("pyChess")

def load_piece_image(piece):
    piece_path = os.path.join(pieces_directory, f"{piece}.png")
    return pygame.image.load(piece_path)

pieces_directory = r'C:\Users\Emile\OneDrive\Uni\Foundation Year\Development Project\Chess Project\Pieces'
pieces = {}
for piece in ['wp', 'wR', 'wN', 'wB', 'wQ', 'wK', 'bp', 'bR', 'bN', 'bB', 'bQ', 'bK']:
    pieces[piece] = load_piece_image(piece)

board = [
    ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
    ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],
    ["--", "--", "--", "--", "--", "--", "--", "--"],
    ["--", "--", "--", "--", "--", "--", "--", "--"],
    ["--", "--", "--", "--", "--", "--", "--", "--"],
    ["--", "--", "--", "--", "--", "--", "--", "--"],
    ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
    ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]
]

first_move = {(6, i): True for i in range(8)}
first_move.update({(1, i): True for i in range(8)})
first_move[(7, 4)] = True
first_move[(0, 4)] = True
first_move[(7, 0)] = True
first_move[(7, 7)] = True
first_move[(0, 0)] = True
first_move[(0, 7)] = True

current_turn = "w"

castling_rights = {
    'K': {'w': True, 'b': True},
    'Q': {'w': True, 'b': True}
}

def draw_board():
    for row in range(8):
        for col in range(8):
            color = WHITE if (row + col) % 2 == 0 else BLUE
            pygame.draw.rect(window, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
            piece = board[row][col]
            if piece != "--":
                piece_image = pieces[piece]
                piece_image = pygame.transform.scale(piece_image, (SQUARE_SIZE, SQUARE_SIZE))
                window.blit(piece_image, (col * SQUARE_SIZE, row * SQUARE_SIZE))

def is_valid_move(piece, start, end, check_castling=True):
    start_row, start_col = start
    end_row, end_col = end
    piece_type = piece[1]
    piece_color = piece[0]

    if board[end_row][end_col] != '--' and board[end_row][end_col][0] == piece_color:
        return False

    if piece_type == 'p':
        if start_col == end_col:
            if (start_row - end_row == 1 and piece[0] == 'w' and board[end_row][end_col] == '--') or \
                    (start_row - end_row == -1 and piece[0] == 'b' and board[end_row][end_col] == '--'):
                return True
            elif (start_row - end_row == 2 and piece[0] == 'w' and start_row == 6 and board[end_row + 1][end_col] == '--' and board[end_row][end_col] == '--') or \
                    (start_row - end_row == -2 and piece[0] == 'b' and start_row == 1 and board[end_row - 1][end_col] == '--' and board[end_row][end_col] == '--'):
                return True
        elif abs(start_col - end_col) == 1 and abs(start_row - end_row) == 1:
            if (start_row - end_row == 1 and piece[0] == 'w' and board[end_row][end_col][0] == 'b') or \
                    (start_row - end_row == -1 and piece[0] == 'b' and board[end_row][end_col][0] == 'w'):
                return True

        if abs(start_row - end_row) == 1 and abs(start_col - end_col) == 1:
            if board[end_row][end_col] == '--' and board[start_row][end_col] != '--':
                if start[0] == 3 and piece[0] == 'w' and board[start_row][end_col][0] == 'b':
                    last_move = board[start_row][end_col]
                    if last_move[1] == 'p' and abs(start_row - end_row) == 1 and abs(start_col - end_col) == 1:
                        temp_piece = board[start_row][end_col]
                        board[start_row][end_col] = '--'
                        if not is_check_after_move(start, end):
                            return True
                        else:
                            board[start_row][end_col] = temp_piece
                elif start[0] == 4 and piece[0] == 'b' and board[start_row][end_col][0] == 'w':
                    last_move = board[start_row][end_col]
                    if last_move[1] == 'p' and abs(start_row - end_row) == 1 and abs(start_col - end_col) == 1:
                        temp_piece = board[start_row][end_col]
                        board[start_row][end_col] = '--'
                        if not is_check_after_move(start, end):
                            return True
                        else:
                            board[start_row][end_col] = temp_piece

    elif piece_type == 'R':
        if start_row == end_row:
            for col in range(min(start_col, end_col) + 1, max(start_col, end_col)):
                if board[start_row][col] != '--':
                    return False
            return True
        elif start_col == end_col:
            for row in range(min(start_row, end_row) + 1, max(start_row, end_row)):
                if board[row][start_col] != '--':
                    return False
            return True
    elif piece_type == 'N':
        if abs(start_row - end_row) == 2 and abs(start_col - end_col) == 1 or abs(start_row - end_row) == 1 and abs(
                start_col - end_col) == 2:
            return True
    elif piece_type == 'B':
        if abs(start_row - end_row) == abs(start_col - end_col):
            for i in range(1, abs(start_row - end_row)):
                row_offset = i if end_row > start_row else -i
                col_offset = i if end_col > start_col else -i
                if board[start_row + row_offset][start_col + col_offset] != '--':
                    return False
            return True
    elif piece_type == 'Q':
        return is_valid_move(piece_color + 'R', start, end) or is_valid_move(piece_color + 'B', start, end)
    elif piece_type == 'K':
        if abs(start_row - end_row) <= 1 and abs(start_col - end_col) <= 1:
            return True
        elif check_castling and is_castling_move(piece, start, end):
            return True

    return False

def is_castling_move(piece, start, end):
    if piece[1] != 'K' or not first_move.get(start, False):
        return False

    start_row, start_col = start
    end_row, end_col = end
    if abs(start_col - end_col) != 2 or start_row != end_row:
        return False

    if end_col - start_col == 2:
        if not castling_rights['K'][piece[0]]:
            return False
        if board[start_row][start_col + 1] != '--' or board[start_row][start_col + 2] != '--':
            return False
        if is_check_after_move(start, (start_row, start_col + 1)) or is_check_after_move(start, end):
            return False
    else:
        if not castling_rights['Q'][piece[0]]:
            return False
        if board[start_row][start_col - 1] != '--' or board[start_row][start_col - 2] != '--' or board[start_row][start_col - 3] != '--':
            return False
        if is_check_after_move(start, (start_row, start_col - 1)) or is_check_after_move(start, end):
            return False

    return True

def is_check():
    king_pos = find_king(current_turn)
    for row in range(8):
        for col in range(8):
            piece = board[row][col]
            if piece != '--' and piece[0] != current_turn:
                if is_valid_move(piece, (row, col), king_pos):
                    return True
    return False

def is_checkmate():
    if not is_check():
        return False

    for row in range(8):
        for col in range(8):
            piece = board[row][col]
            if piece != '--' and piece[0] == current_turn:
                for i in range(8):
                    for j in range(8):
                        if is_valid_move(piece, (row, col), (i, j)) and not is_check_after_move((row, col), (i, j)):
                            return False
    return True

def is_check_after_move(start, end):
    piece = board[start
[0]][start[1]]
    temp_start = board[start[0]][start[1]]
    temp_end = board[end[0]][end[1]]

    board[start[0]][start[1]] = '--'
    board[end[0]][end[1]] = piece

    if is_castling_move(temp_start, start, end):
        if end[1] - start[1] == 2:
            board[start[0]][7] = board[start[0]][5]
            board[start[0]][5] = '--'
        else:
            board[start[0]][0] = board[start[0]][3]
            board[start[0]][3] = '--'

    result = is_check()

    board[start[0]][start[1]] = temp_start
    board[end[0]][end[1]] = temp_end

    return result

def find_king(color):
    for row in range(8):
        for col in range(8):
            piece = board[row][col]
            if piece == color + 'K':
                return row, col

def display_message(message, color):
    font = pygame.font.Font(None, 40)
    text = font.render(message, True, color)
    text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    window.blit(text, text_rect)
    pygame.display.update()
    pygame.time.delay(2000)

def show_game_over_screen(winner):
    font = pygame.font.Font(None, 40)
    button_width = 200
    button_height = 50
    button_x = (WIDTH - button_width) // 2
    button_y = (HEIGHT - button_height) // 2
    new_game_button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
    exit_game_button_rect = pygame.Rect(button_x, button_y + 70, button_width, button_height)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if new_game_button_rect.collidepoint(event.pos):
                    return True  
                elif exit_game_button_rect.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

        window.fill(WHITE)
        draw_board()
       
        pygame.draw.rect(window, BLACK, new_game_button_rect)
        pygame.draw.rect(window, RED, exit_game_button_rect)
       
        new_game_text = font.render("New Game", True, WHITE)
        new_game_text_rect = new_game_text.get_rect(center=new_game_button_rect.center)
        window.blit(new_game_text, new_game_text_rect)

        exit_game_text = font.render("Exit Game", True, WHITE)
        exit_game_text_rect = exit_game_text.get_rect(center=exit_game_button_rect.center)
        window.blit(exit_game_text, exit_game_text_rect)

        pygame.display.update()

def reset_game_state():
    global board, first_move, current_turn, castling_rights
    board = [
        ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
        ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],
        ["--", "--", "--", "--", "--", "--", "--", "--"],
        ["--", "--", "--", "--", "--", "--", "--", "--"],
        ["--", "--", "--", "--", "--", "--", "--", "--"],
        ["--", "--", "--", "--", "--", "--", "--", "--"],
        ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
        ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]
    ]

    first_move = {(6, i): True for i in range(8)}
    first_move.update({(1, i): True for i in range(8)})
    first_move[(7, 4)] = True
    first_move[(0, 4)] = True
    first_move[(7, 0)] = True
    first_move[(7, 7)] = True
    first_move[(0, 0)] = True
    first_move[(0, 7)] = True

    current_turn = "w"

    castling_rights = {
        'K': {'w': True, 'b': True},
        'Q': {'w': True, 'b': True}
    }

def main():
    clock = pygame.time.Clock()
    selected_piece = None
    selected_square = None
    game_over = False
    winner = None
    global current_turn
    
    logo_path = r'C:\Users\Rolle\Documents\Development Project\Chess Project\Pieces\PyChessLogo.png'
    logo = pygame.image.load(logo_path)
    new_width = 250
    new_height = 250
    scaled_logo = pygame.transform.scale(logo, (new_width, new_height))

    menu = True
    while menu:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if 200 <= event.pos[0] <= 400 and 250 <= event.pos[1] <= 300:
                    menu = False
                elif 200 <= event.pos[0] <= 400 and 350 <= event.pos[1] <= 400:
                    pygame.quit()
                    sys.exit()

        window.fill((224, 224, 224))
        logo_rect = scaled_logo.get_rect(center=(WIDTH // 2, 130))
        window.blit(scaled_logo, logo_rect)
        pygame.draw.rect(window, BLACK, (200, 250, 200, 50))
        font = pygame.font.Font(None, 40)
        text = font.render("Start Game", True, WHITE)
        text_rect = text.get_rect(center=(WIDTH // 2, 275))
        window.blit(text, text_rect)
        pygame.draw.rect(window, RED, (200, 350, 200, 50))
        text = font.render("Exit Game", True, WHITE)
        text_rect = text.get_rect(center=(WIDTH // 2, 375))
        window.blit(text, text_rect)
        small_font = pygame.font.Font(None, 18)
        copyright_text = small_font.render("© Emile Rollé", True, (0, 0, 0))
        copyright_rect = copyright_text.get_rect(bottomright=(WIDTH - 10, HEIGHT - 10))
        window.blit(copyright_text, copyright_rect)

        pygame.display.update()
        clock.tick(FPS)

    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game_over:
                    continue

                mouse_pos = pygame.mouse.get_pos()
                col = mouse_pos[0] // SQUARE_SIZE
                row = mouse_pos[1] // SQUARE_SIZE
                piece = board[row][col]

                if selected_piece:
                    if piece != "--" and piece[0] == selected_piece[0]:
                        selected_piece = piece
                        selected_square = (row, col)
                    elif is_valid_move(selected_piece, selected_square, (row, col)):
                        if is_check_after_move(selected_square, (row, col)):
                            continue

                        if is_castling_move(selected_piece, selected_square, (row, col)):
                            if col - selected_square[1] == 2:
                                board[row][5] = board[row][7]
                                board[row][7] = '--'
                            else:
                                board[row][3] = board[row][0]
                                board[row][0] = '--'                        

                        board[selected_square[0]][selected_square[1]] = '--'
                        board[row][col] = selected_piece
                        if first_move.get(selected_square, False):
                            first_move[selected_square] = False
                        if selected_piece[1] == 'K' or selected_piece[1] == 'R':
                            if selected_piece[0] == 'w':
                                castling_rights['K']['w'] = False
                                castling_rights['Q']['w'] = False
                            else:
                                castling_rights['K']['b'] = False
                                castling_rights['Q']['b'] = False
                        selected_piece = None
                        selected_square = None
                        current_turn = 'b' if current_turn == 'w' else 'w'
                        if is_checkmate():
                            game_over = True
                            winner = 'w' if current_turn == 'b' else 'b'
                        elif is_check():
                            display_message("Check!", RED)
                    else:
                        selected_piece = None
                        selected_square = None
                else:
                    if piece != '--' and piece[0] == current_turn:
                        selected_piece = piece
                        selected_square = (row, col)

        window.fill(WHITE)
        draw_board()

        if selected_piece:
            pygame.draw.rect(window, (255, 0, 0),
                             (selected_square[1] * SQUARE_SIZE, selected_square[0] * SQUARE_SIZE, SQUARE_SIZE,
                              SQUARE_SIZE), 5)

        pygame.display.update()
        clock.tick(FPS)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if winner == 'w':
            display_message("Checkmate! White wins!", RED)
        else:
            display_message("Checkmate! Black wins!", RED)

        if show_game_over_screen(winner):
           
            reset_game_state()  
            main()
        else:
            pygame.quit()
            sys.exit()

        pygame.display.update()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
