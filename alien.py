import pygame

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class Alien(pygame.sprite.Sprite):
    """表示单个外星人"""

    def __init__(self, ai_game: AlienInvasion):
        super().__init__()
        pygame.sprite.Sprite.__init__(self)
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.image = pygame.image.load("images/alien.bmp")

        self.rect = self.image.get_rect()
        # 这里将每个外星人的初始位置设置为左上角
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height
        # 存储外星人的水平位置
        self.x = float(self.rect.x)

    def update(self) -> None:
        """左右移动外星人"""
        self.x += self.settings.alien_speed  * self.settings.fleet_direction
        self.rect.x = self.x

    def check_edges(self) -> bool:
        """如果外星人位于屏幕边缘，就返回true"""
        screen_rect = self.screen.get_rect()
        return (self.rect.right >= screen_rect.right ) or (self.rect.left <= 0 )

