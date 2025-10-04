import pygame

from constants.colors import WHITE, TETRIS_YELLOW, TETRIS_CYAN, BLACK


class TetrisButton:
    def __init__(self, x, y, width, height, text, color, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.hover = False
        self.selected = False
        
    def draw(self, surface, font):
        if self.selected:
            color = tuple(min(255, c + 60) for c in self.color)
            border_color = TETRIS_YELLOW
            border_width = 4
        elif self.hover:
            color = tuple(min(255, c + 40) for c in self.color)
            border_color = TETRIS_CYAN
            border_width = 3
        else:
            color = self.color
            border_color = WHITE
            border_width = 2
            
        
        shadow_rect = self.rect.copy()
        shadow_rect.x += 4
        shadow_rect.y += 4
        pygame.draw.rect(surface, BLACK, shadow_rect)
        
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, border_color, self.rect, border_width)
        
        text = font.render(self.text, True, self.text_color)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)
        
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)
        
    def update_hover(self, pos):
        self.hover = self.rect.collidepoint(pos)