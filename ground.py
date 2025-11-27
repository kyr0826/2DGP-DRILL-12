from pico2d import load_image

class Ground:
    def __init__(self):
        self.image = load_image('TUK_GROUND.png')

    def update(self):
        pass

    def draw(self):
        # self.image.draw(1280 // 2, 1024 // 2)
        self.image.draw(int(1280*0.8) // 2, int(1024*0.8) // 2,int(1280*0.8), int(1024*0.8))

