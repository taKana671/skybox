from skybox_base import SkyBoxDemo
from scene import Scene


class CubeMapSky(SkyBoxDemo):

    def __init__(self):
        super().__init__()

    def setup_scene(self):
        self.scene = Scene()
        self.scene.make_cubemap_skybox('skybox')
        self.scene.reparent_to(self.render)


if __name__ == '__main__':
    app = CubeMapSky()
    app.run()