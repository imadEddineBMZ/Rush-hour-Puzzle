import pygame

from constants.colors import BLACK, MARGIN, WHITE



class AnimatedVehicle:
    def __init__(self, vehicle, color, cell_size):
        self.id = vehicle['id']
        self.target_x = vehicle['x']
        self.target_y = vehicle['y']
        self.current_x = float(vehicle['x'])
        self.current_y = float(vehicle['y'])
        self.orientation = vehicle['orientation']
        self.length = vehicle['length']
        self.color = color
        self.cell_size = cell_size
        self.is_animating = False
        
    def update(self, speed=0.15):
        if self.is_animating:
            dx = self.target_x - self.current_x
            dy = self.target_y - self.current_y
            
            if abs(dx) > 0.01:
                self.current_x += dx * speed
            else:
                self.current_x = self.target_x
                
            if abs(dy) > 0.01:
                self.current_y += dy * speed
            else:
                self.current_y = self.target_y
                
            if abs(dx) < 0.01 and abs(dy) < 0.01:
                self.is_animating = False
                return True
        return False
        
    def move_to(self, x, y):
        self.target_x = x
        self.target_y = y
        self.is_animating = True
        
    def draw(self, surface, offset_x, offset_y):
        x_pos = offset_x + self.current_x * self.cell_size
        y_pos = offset_y + self.current_y * self.cell_size
        
        if self.orientation == 'H':
            width = self.length * self.cell_size - MARGIN
            height = self.cell_size - MARGIN
        else:
            width = self.cell_size - MARGIN
            height = self.length * self.cell_size - MARGIN
            
        pygame.draw.rect(surface, self.color, 
                        (x_pos + MARGIN//2, y_pos + MARGIN//2, width, height),
                        border_radius=10)
        
        
        font = pygame.font.Font(None, 36)
        text = font.render(self.id, True, WHITE if self.id == 'X' else BLACK)
        text_rect = text.get_rect(center=(x_pos + width//2 + MARGIN//2, 
                                         y_pos + height//2 + MARGIN//2))
        surface.blit(text, text_rect)