from pico2d import *

import random
import math

import common
import game_framework
import game_world
from behavior_tree import BehaviorTree, Action, Sequence, Condition, Selector

# zombie Run Speed
PIXEL_PER_METER = (10.0 / 0.3)  # 10 pixel 30 cm
RUN_SPEED_KMPH = 10.0  # Km / Hour
RUN_SPEED_MPM = (RUN_SPEED_KMPH * 1000.0 / 60.0)
RUN_SPEED_MPS = (RUN_SPEED_MPM / 60.0)
RUN_SPEED_PPS = (RUN_SPEED_MPS * PIXEL_PER_METER)

# zombie Action Speed
TIME_PER_ACTION = 0.5
ACTION_PER_TIME = 1.0 / TIME_PER_ACTION
FRAMES_PER_ACTION = 10.0

animation_names = ['Walk', 'Idle']


class Zombie:
    images = None

    def load_images(self):
        if Zombie.images == None:
            Zombie.images = {}
            for name in animation_names:
                Zombie.images[name] = [load_image("./zombie/" + name + " (%d)" % i + ".png") for i in range(1, 11)]
            Zombie.font = load_font('ENCR10B.TTF', 40)
            Zombie.marker_image = load_image('hand_arrow.png')

    def __init__(self, x=None, y=None):
        self.x = x if x else random.randint(100, 1180)
        self.y = y if y else random.randint(100, 924)
        self.load_images()
        self.dir = 0.0  # radian 값으로 방향을 표시
        self.speed = 0.0
        self.frame = random.randint(0, 9)
        self.state = 'Idle'
        self.ball_count = 0

        self.tx, self.ty = 500, 1000
        self.bt = None

        self.build_behavior_tree()

        self.patrol_locations = [(43, 274), (1118, 274), (1050, 494), (575, 804), (235, 991), (575, 804), (1050, 494),
                                 (1118, 274)]
        self.loc_no = 0

    def get_bb(self):
        return self.x - 50, self.y - 50, self.x + 50, self.y + 50

    def update(self):
        self.frame = (self.frame + FRAMES_PER_ACTION * ACTION_PER_TIME * game_framework.frame_time) % FRAMES_PER_ACTION
        self.bt.run()

    def draw(self):
        if math.cos(self.dir) < 0:
            Zombie.images[self.state][int(self.frame)].composite_draw(0, 'h', self.x, self.y, 100, 100)
        else:
            Zombie.images[self.state][int(self.frame)].draw(self.x, self.y, 100, 100)
        self.font.draw(self.x - 10, self.y + 60, f'{self.ball_count}', (0, 0, 255))
        Zombie.marker_image.draw(self.tx + 25, self.ty - 25)

        escape_dir_x, escape_dir_y = self.x + (self.x - common.boy.x), self.y + (self.y - common.boy.y)
        draw_circle(escape_dir_x, escape_dir_y, int(PIXEL_PER_METER * 0.2), 255, 0, 255)
        draw_circle(self.x, self.y, int(PIXEL_PER_METER * 7), 255, 255, 0)
        draw_rectangle(*self.get_bb())

    def handle_event(self, event):
        pass

    def handle_collision(self, group, other):
        if group == 'zombie:ball':
            self.ball_count += 1

    def set_target_location(self, x=None, y=None):
        if not x or not y:
            raise ValueError('Location should be given')
        self.tx, self.ty = x, y
        return BehaviorTree.SUCCESS

    def distance_less_than(self, x1, y1, x2, y2, r):
        distance2 = (x1 - x2) ** 2 + (y1 - y2) ** 2
        return distance2 < (PIXEL_PER_METER * r) ** 2

    def move_little_to(self, tx, ty):
        self.dir = math.atan2(ty - self.y, tx - self.x)
        distance = RUN_SPEED_PPS * game_framework.frame_time
        self.x += distance * math.cos(self.dir)
        self.y += distance * math.sin(self.dir)

    def move_to(self, r=0.5):
        self.state = 'Walk'
        self.move_little_to(self.tx, self.ty)
        if self.distance_less_than(self.tx, self.ty, self.x, self.y, r):
            return BehaviorTree.SUCCESS
        return BehaviorTree.RUNNING

    def set_random_location(self):
        self.tx, self.ty = random.randint(100, int(1280 * 0.8) - 100), random.randint(100, int(1024 * 0.8) - 100)
        # self.tx, self.ty = random.randint(100, 1280-100), random.randint(100,1024-100)
        return BehaviorTree.SUCCESS

    def if_boy_nearby(self, distance):
        if self.distance_less_than(common.boy.x, common.boy.y, self.x, self.y, distance):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.FAIL

    def move_to_boy(self, r=0.5):
        self.state = 'Walk'
        self.move_little_to(common.boy.x, common.boy.y)
        if self.distance_less_than(common.boy.x, common.boy.y, self.x, self.y, r):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.RUNNING

    def get_patrol_location(self):
        self.tx, self.ty = self.patrol_locations[self.loc_no]
        self.loc_no = (self.loc_no + 1) % len(self.patrol_locations)

        self.tx = int(self.tx * 0.8)
        self.ty = int(self.ty * 0.8)
        return BehaviorTree.SUCCESS

    def have_more_ball(self):
        return BehaviorTree.SUCCESS if self.ball_count > common.boy.ball_count else BehaviorTree.FAIL

    def escape_from_boy(self):
        escape_dir_x, escape_dir_y = self.x + (self.x - common.boy.x), self.y + (self.y - common.boy.y)
        self.move_little_to(escape_dir_x, escape_dir_y)
        if self.distance_less_than(common.boy.x, common.boy.y, self.x, self.y, 7):
            return BehaviorTree.RUNNING
        else:
            return BehaviorTree.SUCCESS

    def build_behavior_tree(self):
        chase_con = Condition("More Ball than Boy?", self.have_more_ball)
        chase_act = Action("Move to boy", self.move_to_boy)
        chase_sq = Sequence("chase boy", chase_con, chase_act)

        esc_act = Action("Escape", self.escape_from_boy)
        chase_or_escape_sel = Selector("Chase or Escape", chase_sq, esc_act)

        dist_con = Condition("Distance between boys", self.if_boy_nearby, 7)
        competition_sq = Sequence("Competition boy", dist_con, chase_or_escape_sel)

        get_patrol_location = Action("Get Patrol Location", self.get_patrol_location)
        move_to_location = Action("Move to location", self.move_to)
        patrol_sq = Sequence("Patrol", get_patrol_location, move_to_location)

        root = comp_or_patrol_sel = Selector("Competition or Patrol", competition_sq, patrol_sq)
        self.bt = BehaviorTree(root)
