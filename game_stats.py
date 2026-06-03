from settings import Settings
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from alien_invasion import AlienInvasion

class GameStats:
    """跟踪游戏的统计信息"""
    def __init__(self, ai_game: AlienInvasion):
        """初始化统计信息"""
        self.settings = ai_game.settings
        self.ships_left = 0 # 本句用来消除变量不在构造中创建初始化导致的编译器警告
        self.reset_stats()

    def reset_stats(self) -> None:
        """初始化在游戏运行期间可能变化的统计信息"""
        self.ships_left = self.settings.ship_limit