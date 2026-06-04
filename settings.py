class Settings:
    def __init__(self):
        """初始化游戏设置"""
        # 屏幕设置
        self.screen_width = 1200
        self.screen_height = 600
        self.bg_color = (230, 230, 230)

        # 飞船设置
        self.ship_speed = 1.5
        self.ship_limit = 1  # 最大可用的命数

        # 子弹设置
        self.bullet_speed = 2.5
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_color = (60, 60, 60)

        # 子弹组设置
        self.bullets_allowed = 3

        # 外星人设置
        self.alien_speed = 1.0
        self.fleet_drop_speed = 10

        # fleet_direction 为1表示向右移动，-1表示向左移动
        self.fleet_direction = 1

        # 增加游戏速度的阶梯度
        self.speedup_scale = 1.1

        # 记分设置
        self.alien_points = 50
        # 外星人分数的提高膨胀系数
        self.score_scale = 1.5

        self.initialize_dynamic_setting()


    def initialize_dynamic_setting(self):
        """初始化随游戏进行而变化的设置"""
        self.ship_speed = 1.5
        self.bullet_speed = 2.5
        self.alien_speed = 1.0

        # fleet_direction 1表示向右，-1表示向左
        self.fleet_direction = 1

    def increase_speed(self):
        """提高速度设置的值"""
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale

        self.alien_points = int(self.alien_points * self.speedup_scale)
        print("分数膨胀系数：",self.alien_points)
