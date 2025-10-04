import pygame
import sys
from pathlib import Path
from presentation.AnimatedVehicule import AnimatedVehicle
from domain.Node import bfs, a_star, heuristic_h1, heuristic_h2, heuristic_h3
from domain.RushHourPuzzle import RushHourPuzzle
from presentation.Button import TetrisButton
from constants.colors import BG_COLOR, BLACK, CELL_SIZE, DARK_GRAY, EXIT_COLOR, FPS, GRAY, GRID_COLOR, MARGIN, TETRIS_BLUE, TETRIS_CYAN, TETRIS_GREEN, TETRIS_ORANGE, TETRIS_PURPLE, TETRIS_RED, TETRIS_YELLOW, VEHICLE_COLORS, WHITE, WINDOW_HEIGHT, WINDOW_WIDTH

pygame.init()
class RushHourGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("RUSH HOUR")
        self.clock = pygame.time.Clock()
        self.state = "select_puzzle"
        self.puzzle = None
        self.solution = None
        self.current_step = 0
        self.animated_vehicles = []
        self.is_animating = False
        self.nodes_explored = 0
        self.max_frontier_size = 0
        self.solution_cost = 0
        
        self.selected_csv = None
        self.selected_algorithm = None
        
        
        font_path = Path("font") / "Games.ttf"
        self.title_font = pygame.font.Font(str(font_path), 72)
        self.large_font = pygame.font.Font(str(font_path), 48)
        self.medium_font = pygame.font.Font(str(font_path), 36)
        self.small_font = pygame.font.Font(str(font_path), 28)
        
        self.csv_files = self.get_csv_files()
        self.create_buttons()
        
    def get_csv_files(self):
        csv_dir = Path("csv")
        if csv_dir.exists():
            return sorted([f.name for f in csv_dir.glob("*.csv")])
        return []
        
    def create_buttons(self):
        self.csv_buttons = []
        start_x = 50
        start_y = 150
        for i, csv_file in enumerate(self.csv_files):
            btn = TetrisButton(start_x, start_y + i * 65, 250, 55, 
                             csv_file.replace('.csv', ''), TETRIS_BLUE)
            self.csv_buttons.append(btn)
            
        self.algo_buttons = [
            TetrisButton(200, 200, 220, 60, "BFS", TETRIS_GREEN),
            TetrisButton(200, 280, 220, 60, "A* (h1)", TETRIS_ORANGE),
            TetrisButton(200, 360, 220, 60, "A* (h2)", TETRIS_PURPLE),
            TetrisButton(200, 440, 220, 60, "A* (h3)", TETRIS_CYAN)
        ]
        
        self.next_button = TetrisButton(400, 600, 180, 60, "NEXT >>", TETRIS_CYAN)
        self.start_button = TetrisButton(400, 600, 180, 60, "START", TETRIS_GREEN)
        self.back_button = TetrisButton(200, 600, 180, 60, "<< BACK", TETRIS_ORANGE)
        
        self.step_button = TetrisButton(700, 480, 200, 55, "NEXT STEP", TETRIS_GREEN)
        self.auto_button = TetrisButton(700, 545, 200, 55, "AUTO PLAY", TETRIS_CYAN)
        self.menu_button = TetrisButton(700, 610, 200, 55, "MAIN MENU", TETRIS_ORANGE)
        
        self.auto_play = False
        
    def load_puzzle(self, csv_file):
        csv_path = Path("csv") / csv_file
        self.puzzle = RushHourPuzzle(str(csv_path))
        self.create_animated_vehicles()
        
    def create_animated_vehicles(self):
        self.animated_vehicles = []
        color_idx = 0
        
        for vehicle in self.puzzle.vehicles:
            if vehicle['id'] == 'X':
                color = TETRIS_RED
            else:
                color = VEHICLE_COLORS[color_idx % len(VEHICLE_COLORS)]
                color_idx += 1
                
            animated = AnimatedVehicle(vehicle, color, CELL_SIZE)
            self.animated_vehicles.append(animated)
            
    def solve_puzzle(self):
        if not self.selected_csv or not self.selected_algorithm:
            return
            
        if self.selected_algorithm == "BFS":
            result_node, nodes, max_frontier = bfs(self.puzzle)
        elif self.selected_algorithm == "A* (h1)":
            result_node, nodes, max_frontier = a_star(self.puzzle, heuristic_h1)
        elif self.selected_algorithm == "A* (h2)":
            result_node, nodes, max_frontier = a_star(self.puzzle, heuristic_h2)
        elif self.selected_algorithm == "A* (h3)":
            result_node, nodes, max_frontier = a_star(self.puzzle, heuristic_h3)
        else:
            return
            
        if result_node:
            self.solution = result_node.getSolution()
            self.nodes_explored = nodes
            self.max_frontier_size = max_frontier
            self.solution_cost = len(self.solution)
            self.current_step = 0
            self.state = "solving"
        else:
            print("No solution found!")
            
    def apply_next_move(self):
        if self.current_step >= len(self.solution):
            self.state = "finished"
            return
            
        vehicle_id, direction = self.solution[self.current_step]
        
        for av in self.animated_vehicles:
            if av.id == vehicle_id:
                if direction == 'left':
                    av.move_to(av.target_x - 1, av.target_y)
                elif direction == 'right':
                    av.move_to(av.target_x + 1, av.target_y)
                elif direction == 'up':
                    av.move_to(av.target_x, av.target_y - 1)
                elif direction == 'down':
                    av.move_to(av.target_x, av.target_y + 1)
                    
                self.is_animating = True
                break
                
        self.current_step += 1
        
    def draw_tetris_title(self, text, y_pos):
        shadow = self.title_font.render(text, True, BLACK)
        title = self.title_font.render(text, True, TETRIS_CYAN)
        
        shadow_rect = shadow.get_rect(center=(WINDOW_WIDTH//2 + 4, y_pos + 4))
        title_rect = title.get_rect(center=(WINDOW_WIDTH//2, y_pos))
        
        self.screen.blit(shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
    def draw_board_preview(self, x, y, scale=0.8):
        if not self.puzzle:
            return
            
        preview_cell = int(CELL_SIZE * scale)
        board_width = self.puzzle.board_width * preview_cell
        board_height = self.puzzle.board_height * preview_cell
        
        pygame.draw.rect(self.screen, GRAY, (x, y, board_width, board_height))
        
        for i in range(self.puzzle.board_height + 1):
            pygame.draw.line(self.screen, GRID_COLOR,
                           (x, y + i * preview_cell),
                           (x + board_width, y + i * preview_cell), 1)
                           
        for i in range(self.puzzle.board_width + 1):
            pygame.draw.line(self.screen, GRID_COLOR,
                           (x + i * preview_cell, y),
                           (x + i * preview_cell, y + board_height), 1)
        
        exit_y = self.puzzle.board_height // 2
        pygame.draw.rect(self.screen, EXIT_COLOR,
                        (x + board_width - 5, 
                         y + exit_y * preview_cell - preview_cell//2,
                         10, preview_cell))
        
        for wall_x, wall_y in self.puzzle.walls:
            pygame.draw.rect(self.screen, BLACK,
                           (x + wall_x * preview_cell + MARGIN//2,
                            y + wall_y * preview_cell + MARGIN//2,
                            preview_cell - MARGIN, preview_cell - MARGIN))
        
        for av in self.animated_vehicles:
            x_pos = x + av.current_x * preview_cell
            y_pos = y + av.current_y * preview_cell
            
            if av.orientation == 'H':
                width = av.length * preview_cell - MARGIN
                height = preview_cell - MARGIN
            else:
                width = preview_cell - MARGIN
                height = av.length * preview_cell - MARGIN
                
            pygame.draw.rect(self.screen, av.color, 
                            (x_pos + MARGIN//2, y_pos + MARGIN//2, width, height))
            
    def draw_select_puzzle(self):
        self.screen.fill(BG_COLOR)
        
        for i in range(20):
            x = (i * 47) % WINDOW_WIDTH
            y = (i * 73) % WINDOW_HEIGHT
            size = (i % 3) + 1
            pygame.draw.circle(self.screen, DARK_GRAY, (x, y), size)
        
        self.draw_tetris_title("RUSH HOUR", 50)
        
        
        subtitle = self.medium_font.render("Choose a puzzle file", True, TETRIS_YELLOW)
        self.screen.blit(subtitle, (50, 110))
        
        
        for btn in self.csv_buttons:
            btn.selected = (btn.text + '.csv' == self.selected_csv)
            btn.draw(self.screen, self.small_font)
        
        
        if self.selected_csv and self.puzzle:
            preview_label = self.medium_font.render("PREVIEW", True, TETRIS_CYAN)
            self.screen.blit(preview_label, (550, 110))
            self.draw_board_preview(400, 150)
        
        
        if self.selected_csv:
            self.next_button.draw(self.screen, self.medium_font)
        
    def draw_select_algorithm(self):
        self.screen.fill(BG_COLOR)
        
        self.draw_tetris_title("SELECT ALGORITHM", 50)
        
        subtitle = self.medium_font.render("Choose solving method", True, TETRIS_YELLOW)
        self.screen.blit(subtitle, (200, 120))
        
        for btn in self.algo_buttons:
            btn.selected = (btn.text == self.selected_algorithm)
            btn.draw(self.screen, self.medium_font)
        
        descriptions = {
            "BFS": "Breadth-First Search",
            "A* (h1)": "Blocking vehicles heuristic",
            "A* (h2)": "Distance heuristic",
            "A* (h3)": "Combined heuristic"
        }
        
        desc_x = 500
        desc_y = 220
        for algo, desc in descriptions.items():
            color = TETRIS_CYAN if algo == self.selected_algorithm else WHITE
            text = self.small_font.render(f"{algo}: {desc}", True, color)
            self.screen.blit(text, (desc_x, desc_y))
            desc_y += 80
        
        self.back_button.draw(self.screen, self.medium_font)
        if self.selected_algorithm:
            self.start_button.draw(self.screen, self.medium_font)
        
    def draw_board(self):
        if not self.puzzle:
            return
            
        board_width = self.puzzle.board_width * CELL_SIZE
        board_height = self.puzzle.board_height * CELL_SIZE
        offset_x = 50
        offset_y = 100
        
        pygame.draw.rect(self.screen, GRAY, 
                        (offset_x, offset_y, board_width, board_height))
        
        for i in range(self.puzzle.board_height + 1):
            pygame.draw.line(self.screen, GRID_COLOR,
                           (offset_x, offset_y + i * CELL_SIZE),
                           (offset_x + board_width, offset_y + i * CELL_SIZE), 2)
                           
        for i in range(self.puzzle.board_width + 1):
            pygame.draw.line(self.screen, GRID_COLOR,
                           (offset_x + i * CELL_SIZE, offset_y),
                           (offset_x + i * CELL_SIZE, offset_y + board_height), 2)
        
        exit_y = self.puzzle.board_height // 2
        pygame.draw.rect(self.screen, EXIT_COLOR,
                        (offset_x + board_width - 5, 
                         offset_y + exit_y * CELL_SIZE - CELL_SIZE//2,
                         15, CELL_SIZE))
        
        for wall_x, wall_y in self.puzzle.walls:
            pygame.draw.rect(self.screen, BLACK,
                           (offset_x + wall_x * CELL_SIZE + MARGIN//2,
                            offset_y + wall_y * CELL_SIZE + MARGIN//2,
                            CELL_SIZE - MARGIN, CELL_SIZE - MARGIN))
        
        for av in self.animated_vehicles:
            av.draw(self.screen, offset_x, offset_y)
            
    def draw_stats_panel(self):
        x = 650
        y = 120
        
        panel_width = 320
        panel_height = 360
        pygame.draw.rect(self.screen, DARK_GRAY, (x-10, y-10, panel_width, panel_height))
        pygame.draw.rect(self.screen, TETRIS_CYAN, (x-10, y-10, panel_width, panel_height), 3)
        
        stats = [
            ("ALGORITHM", self.selected_algorithm),
            ("NODES", str(self.nodes_explored)),
            ("FRONTIER", str(self.max_frontier_size)),
            ("COST", str(self.solution_cost)),
            ("STEP", f"{self.current_step}/{self.solution_cost}")
        ]
        
        for i, (label, value) in enumerate(stats):
            label_text = self.small_font.render(label, True, TETRIS_YELLOW)
            value_text = self.medium_font.render(str(value), True, WHITE)
            self.screen.blit(label_text, (x, y + i * 70))
            self.screen.blit(value_text, (x, y + i * 70 + 28))
            
    def draw_solving(self):
        self.screen.fill(BG_COLOR)
        
        title = self.large_font.render("SOLVING...", True, TETRIS_CYAN)
        self.screen.blit(title, (50, 30))
        
        self.draw_board()
        self.draw_stats_panel()
        
        if self.current_step < len(self.solution):
            self.step_button.draw(self.screen, self.small_font)
            self.auto_button.draw(self.screen, self.small_font)
        
        self.menu_button.draw(self.screen, self.small_font)
            
    def draw_finished(self):
        self.screen.fill(BG_COLOR)
        
        self.draw_tetris_title("COMPLETED!", 30)
        
        self.draw_board()
        self.draw_stats_panel()
        
        victory_text = self.large_font.render("PUZZLE SOLVED!", True, TETRIS_GREEN)
        victory_rect = victory_text.get_rect(center=(WINDOW_WIDTH//2, 600))
        
        if pygame.time.get_ticks() % 1000 < 500:
            self.screen.blit(victory_text, victory_rect)
        
        self.menu_button.draw(self.screen, self.small_font)
        
    def handle_select_puzzle_click(self, pos):
        for btn in self.csv_buttons:
            if btn.is_clicked(pos):
                self.selected_csv = btn.text + '.csv'
                self.load_puzzle(self.selected_csv)
                
        if self.selected_csv and self.next_button.is_clicked(pos):
            self.state = "select_algorithm"
            
    def handle_select_algorithm_click(self, pos):
        for btn in self.algo_buttons:
            if btn.is_clicked(pos):
                self.selected_algorithm = btn.text
                
        if self.back_button.is_clicked(pos):
            self.state = "select_puzzle"
            self.selected_algorithm = None
            
        if self.selected_algorithm and self.start_button.is_clicked(pos):
            self.solve_puzzle()
            
    def handle_solving_click(self, pos):
        if self.step_button.is_clicked(pos) and not self.is_animating:
            self.apply_next_move()
            
        if self.auto_button.is_clicked(pos):
            self.auto_play = not self.auto_play
            self.auto_button.text = "PAUSE" if self.auto_play else "AUTO PLAY"
            
        if self.menu_button.is_clicked(pos):
            self.reset()
            
    def reset(self):
        self.state = "select_puzzle"
        self.puzzle = None
        self.solution = None
        self.current_step = 0
        self.animated_vehicles = []
        self.is_animating = False
        self.auto_play = False
        self.selected_csv = None
        self.selected_algorithm = None
        self.auto_button.text = "AUTO PLAY"
        
    def update(self):
        if self.is_animating:
            all_done = True
            for av in self.animated_vehicles:
                if av.is_animating:
                    if not av.update():
                        all_done = False
                        
            if all_done:
                self.is_animating = False
                
        if self.auto_play and not self.is_animating and self.state == "solving":
            if self.current_step < len(self.solution):
                self.apply_next_move()
            else:
                self.auto_play = False
                
    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            mouse_pos = pygame.mouse.get_pos()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.state == "select_puzzle":
                        self.handle_select_puzzle_click(mouse_pos)
                    elif self.state == "select_algorithm":
                        self.handle_select_algorithm_click(mouse_pos)
                    elif self.state == "solving":
                        self.handle_solving_click(mouse_pos)
                    elif self.state == "finished":
                        if self.menu_button.is_clicked(mouse_pos):
                            self.reset()
            
            if self.state == "select_puzzle":
                for btn in self.csv_buttons:
                    btn.update_hover(mouse_pos)
                if self.selected_csv:
                    self.next_button.update_hover(mouse_pos)
            elif self.state == "select_algorithm":
                for btn in self.algo_buttons:
                    btn.update_hover(mouse_pos)
                self.back_button.update_hover(mouse_pos)
                if self.selected_algorithm:
                    self.start_button.update_hover(mouse_pos)
            elif self.state == "solving":
                self.step_button.update_hover(mouse_pos)
                self.auto_button.update_hover(mouse_pos)
                self.menu_button.update_hover(mouse_pos)
            elif self.state == "finished":
                self.menu_button.update_hover(mouse_pos)
                
            self.update()
            
            if self.state == "select_puzzle":
                self.draw_select_puzzle()
            elif self.state == "select_algorithm":
                self.draw_select_algorithm()
            elif self.state == "solving":
                self.draw_solving()
            elif self.state == "finished":
                self.draw_finished()
                
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()


