from pico2d import open_canvas, delay, close_canvas
import game_framework

import play_mode as start_mode

open_canvas(int(1280*0.8), int(1024*0.8))
# open_canvas(1280, 1024)
game_framework.run(start_mode)
close_canvas()

