from skybox_base import SkyBoxDemo
from scene import Scene


class DisplayRegionSky(SkyBoxDemo):

    def __init__(self):
        super().__init__()

    def setup_scene(self):
        self.scene = Scene()
        self.scene.make_display_region_skybox('skybox')
        self.scene.reparent_to(self.render)


if __name__ == '__main__':
    app = DisplayRegionSky()
    app.run()