import sys
from time import sleep

import pygame

from settings import Settings
from ship import Ship
from bullet import Bullet
from alien import Alien
from game_stats import GameStats
from button import Button
from scoreboard import Scoreboard


class AlienInvasion:
    """管理游戏资源和行为的类"""

    def __init__(self):
        """初始化游戏并创建游戏资源"""
        pygame.init()
        self.settings = Settings()
        self.clock = pygame.time.Clock()
        # set_mode((0,0),pygame.FULLSCREEN) 全屏模式
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
        # 标题
        pygame.display.set_caption("Alien Invasion")
        # 游戏启动后处于活动状态

        self.stats = GameStats(self)
        self.sb = Scoreboard(self)
        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()

        self.game_active = False

        # 按钮
        self.play_button = Button(self, "Play")

    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._check_events()
            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()

            self._update_screen()
            # 尽量保持60帧，后续可以调整，如果不稳定，可以不使用clock，直接
            # 通过调整游戏设置来让game在对应的系统中平稳运行
            self.clock.tick(60)

    def _update_bullets(self) -> None:
        """更新子弹组"""
        self.bullets.update()
        self._del_outer_bullet()

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self) -> None:
        # 检查子弹是否击中外星人，如果击中，删除对应的子弹和外星人
        # groupcollide 返回碰撞的两个精灵组，map格式
        collisions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)
        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()
        if not self.aliens:
            # 删除现有的子弹并创建一个新的外星舰队
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            # 提高等级
            self.stats.level += 1
            self.sb.prep_level()

    def _update_aliens(self) -> None:
        """检查是否有外星人位于屏幕边缘，并更新外星舰队的位置"""
        self._check_fleet_edges()
        self.aliens.update()
        # 检测外星人和非床之间的碰撞
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()
        # 检查是否到了底部
        self._check_alien_bottom()

    def _ship_hit(self) -> None:
        """响应飞船和外星人的碰撞"""
        if self.stats.ships_left > 0:
            # 将ship_left减1
            self.stats.ships_left -= 1
            self.sb.prep_ships()
            # 清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()
            # 创建一个新的外星舰队，并将飞船放在屏幕底部中央
            self._create_fleet()
            self.ship.center_ship()
            sleep(.5)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)

    def _check_alien_bottom(self):
        """检查是否有外星人到达了屏幕的下边缘"""
        for alienSprite in self.aliens.sprites():
            if alienSprite.rect.bottom >= self.settings.screen_height:
                # 像飞船被撞倒一样进行处理
                self._ship_hit()
                break

    def _check_events(self) -> None:
        """监听键盘和鼠标事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)

    def _check_play_button(self, mouse_pos: tuple) -> None:
        """在玩家单击play按钮时开始新游戏"""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            # 还原游戏设置
            self.settings.initialize_dynamic_setting()
            # 重制游戏的统计信息
            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()

            self.game_active = True
            # 清空外星人列表和子弹
            self.bullets.empty()
            self.aliens.empty()
            # 创建一个新的外星舰队，并将飞船放在屏幕底部中央
            self._create_fleet()
            self.ship.center_ship()

            # 隐藏光标
            pygame.mouse.set_visible(False)

    def _check_keydown_events(self, event: pygame.event.Event) -> None:
        """监听按下的事件"""
        if event.key == pygame.K_RIGHT:
            # 向右移动
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            # 向左移动
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()

    def _check_keyup_events(self, event: pygame.event.Event) -> None:
        """监听抬起的事件"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _check_fleet_edges(self) -> None:
        """在有外星人到达边缘时采取相应的措施"""
        for alienSprite in self.aliens.sprites():
            if alienSprite.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self) -> None:
        """将整个外星舰队向下移动，并改变他们的方向"""
        for alienSprite in self.aliens.sprites():
            alienSprite.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _fire_bullet(self) -> None:
        """创建一颗子弹，并将其加入bullets中"""
        if len(self.bullets.sprites()) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _del_outer_bullet(self) -> None:
        """删除已消失的子弹"""
        for bullet in self.bullets.sprites():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        # 剩下的子弹
        # remaining_size = len(self.bullets.sprites())
        # if remaining_size > 0:
        #     print("子弹数量：", remaining_size)

    def _create_fleet(self) -> None:
        """创建一个外星人舰队"""
        place_alien = Alien(self)
        alien_width, alien_height = place_alien.rect.size

        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += 2 * alien_width

            # Finished a row; reset x value, and increment y value.
            current_x = alien_width
            current_y += 2 * alien_height

    def _create_alien(self, x_position, y_position) -> None:
        """创建一个外星人并将其放入aliens中"""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _update_screen(self) -> None:
        """更新屏幕上的图像，并切换到新屏幕"""
        # 每次循环时都重绘屏幕
        self.screen.fill(self.settings.bg_color)
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)
        self.sb.show_score()

        if not self.game_active:
            self.play_button.draw_button()
        # 让最近绘制的屏幕可见
        pygame.display.flip()


if __name__ == "__main__":
    alien = AlienInvasion()
    alien.run_game()
