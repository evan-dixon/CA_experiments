import numpy as np
import pygame
import sys

WIDTH = 100
CELL_SIZE = 8
HEIGHT = 100
INITIAL_SCROLL_SPEED = 0.5  # Pixels per frame (adjust for faster/slower scroll)
MIN_SCROLL_SPEED = 0.1
MAX_SCROLL_SPEED = 5.0
SPEED_INCREMENT = 0.1

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
ALIVE_COLOR = (255, 100, 50)  # Orange-red
DEAD_COLOR = (20, 20, 30)     # Dark blue-gray

def next_state(cells, rule=30):
    width = len(cells)
    rule_bits = [int(bit) for bit in np.binary_repr(rule, width=8)]
    left_neighbors = np.roll(cells, 1)
    right_neighbors = np.roll(cells, -1)
    next_generation = np.zeros(width, dtype=int)
    for i in range(len(cells)):
        A = left_neighbors[i]
        B = cells[i]
        C = right_neighbors[i]
        index = (A << 2) | (B << 1) | C
        next_generation[i] = rule_bits[7 - index]
    return next_generation

def draw_cells(screen, history, current_row, scroll_offset):
    """Draw all generations in the history buffer with smooth scrolling"""
    # Draw an extra row to handle scrolling smoothly
    for row in range(HEIGHT + 1):
        for col in range(WIDTH):
            cell_value = history[(current_row + row) % HEIGHT][col]
            color = ALIVE_COLOR if cell_value == 1 else DEAD_COLOR
            y_pos = row * CELL_SIZE - scroll_offset
            pygame.draw.rect(screen, color, 
                           (col * CELL_SIZE, y_pos, 
                            CELL_SIZE, CELL_SIZE))

if __name__ == "__main__":
    # Initialize pygame
    pygame.init()
    screen = pygame.display.set_mode((WIDTH * CELL_SIZE, HEIGHT * CELL_SIZE))
    pygame.display.set_caption("Wolfram Elementary Cellular Automaton")
    clock = pygame.time.Clock()
    
    # Initialize with a single cell in the middle
    cells = np.zeros(WIDTH, dtype=int)
    cells[WIDTH // 2] = 1
    
    # History buffer to store all generations
    history = np.zeros((HEIGHT, WIDTH), dtype=int)
    current_row = 0
    scroll_offset = 0.0  # Smooth scrolling offset
    current_rule = 30  # Starting rule
    scroll_speed = INITIAL_SCROLL_SPEED
    
    # Input mode for entering rule number
    input_mode = False
    input_text = ""
    
    running = True
    paused = False
    
    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if input_mode:
                    # Handle text input for rule number
                    if event.key == pygame.K_RETURN:
                        # Apply the new rule
                        if input_text.isdigit():
                            new_rule = int(input_text)
                            if 0 <= new_rule <= 255:
                                current_rule = new_rule
                                # Reset the simulation with new rule
                                cells = np.zeros(WIDTH, dtype=int)
                                cells[WIDTH // 2] = 1
                                history = np.zeros((HEIGHT, WIDTH), dtype=int)
                                current_row = 0
                                scroll_offset = 0.0
                        input_mode = False
                        input_text = ""
                    elif event.key == pygame.K_ESCAPE:
                        # Cancel input
                        input_mode = False
                        input_text = ""
                    elif event.key == pygame.K_BACKSPACE:
                        input_text = input_text[:-1]
                    elif event.unicode.isdigit() and len(input_text) < 3:
                        input_text += event.unicode
                else:
                    # Normal mode key handling
                    if event.key == pygame.K_SPACE:
                        paused = not paused
                    elif event.key == pygame.K_n:
                        # Enter input mode for new rule
                        input_mode = True
                        input_text = ""
                        paused = True  # Pause while entering
                    elif event.key == pygame.K_r:
                        # Reset with random initial state
                        cells = np.random.randint(0, 2, WIDTH, dtype=int)
                        history = np.zeros((HEIGHT, WIDTH), dtype=int)
                        current_row = 0
                        scroll_offset = 0.0
                    elif event.key == pygame.K_c:
                        # Reset with single center cell
                        cells = np.zeros(WIDTH, dtype=int)
                        cells[WIDTH // 2] = 1
                        history = np.zeros((HEIGHT, WIDTH), dtype=int)
                        current_row = 0
                        scroll_offset = 0.0
                    elif event.key == pygame.K_UP or event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                        # Increase scroll speed
                        scroll_speed = min(scroll_speed + SPEED_INCREMENT, MAX_SCROLL_SPEED)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_MINUS:
                        # Decrease scroll speed
                        scroll_speed = max(scroll_speed - SPEED_INCREMENT, MIN_SCROLL_SPEED)
        
        if not paused:
            # Smooth scrolling
            scroll_offset += scroll_speed
            
            # When we've scrolled a full cell height, move to next generation
            if scroll_offset >= CELL_SIZE:
                scroll_offset -= CELL_SIZE
                
                # Store current generation
                history[current_row] = cells
                
                # Compute next generation
                cells = next_state(cells, rule=current_rule)
                
                # Move to next row (circular buffer)
                current_row = (current_row + 1) % HEIGHT
        
        # Draw everything
        screen.fill(BLACK)
        draw_cells(screen, history, current_row, scroll_offset)
        
        # Draw status and info text
        font = pygame.font.Font(None, 24)
        small_font = pygame.font.Font(None, 20)
        
        # Top status bar - show rule and speed
        status_text = f"Rule: {current_rule} | Speed: {scroll_speed:.1f}x | {'PAUSED' if paused else 'RUNNING'}"
        status_surface = font.render(status_text, True, WHITE)
        status_rect = status_surface.get_rect()
        status_rect.topleft = (5, 5)
        
        # Draw semi-transparent background for status
        s = pygame.Surface((status_rect.width + 10, status_rect.height + 5))
        s.set_alpha(180)
        s.fill(BLACK)
        screen.blit(s, (0, 0))
        screen.blit(status_surface, status_rect)
        
        # Input mode overlay
        if input_mode:
            input_prompt = f"Enter Rule (0-255): {input_text}_"
            input_surface = font.render(input_prompt, True, WHITE)
            input_rect = input_surface.get_rect()
            input_rect.center = (WIDTH * CELL_SIZE // 2, HEIGHT * CELL_SIZE // 2)
            
            # Draw prominent background for input
            input_bg = pygame.Surface((input_rect.width + 40, input_rect.height + 20))
            input_bg.set_alpha(230)
            input_bg.fill((50, 50, 100))
            input_bg_rect = input_bg.get_rect(center=input_rect.center)
            screen.blit(input_bg, input_bg_rect)
            screen.blit(input_surface, input_rect)
            
            # Draw instruction below
            instr_text = "Press ENTER to apply, ESC to cancel"
            instr_surface = small_font.render(instr_text, True, WHITE)
            instr_rect = instr_surface.get_rect()
            instr_rect.centerx = input_rect.centerx
            instr_rect.top = input_rect.bottom + 10
            screen.blit(instr_surface, instr_rect)
        
        # Bottom help text
        help_lines = [
            "N: New Rule | SPACE: Pause | R: Random | C: Center",
            "UP/DOWN or +/-: Adjust Speed"
        ]
        
        y_offset = HEIGHT * CELL_SIZE - 10
        max_width = 0
        for line in reversed(help_lines):
            help_surface = small_font.render(line, True, WHITE)
            help_rect = help_surface.get_rect()
            help_rect.bottomleft = (5, y_offset)
            max_width = max(max_width, help_rect.width)
            y_offset = help_rect.top - 2
        
        # Draw semi-transparent background for help text
        help_bg = pygame.Surface((max_width + 10, HEIGHT * CELL_SIZE - y_offset))
        help_bg.set_alpha(180)
        help_bg.fill(BLACK)
        screen.blit(help_bg, (0, y_offset))
        
        # Draw help text
        y_offset = HEIGHT * CELL_SIZE - 10
        for line in reversed(help_lines):
            help_surface = small_font.render(line, True, WHITE)
            help_rect = help_surface.get_rect()
            help_rect.bottomleft = (5, y_offset)
            screen.blit(help_surface, help_rect)
            y_offset = help_rect.top - 2
        
        pygame.display.flip()
        clock.tick(60)  # 60 FPS for smooth scrolling
    
    pygame.quit()
    sys.exit()
        