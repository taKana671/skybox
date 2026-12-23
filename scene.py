from panda3d.bullet import BulletRigidBodyNode
from panda3d.bullet import BulletBoxShape, BulletHeightfieldShape, ZUp
from panda3d.core import NodePath, PandaNode
from panda3d.core import BitMask32, Point3, Vec3
from panda3d.core import Filename, PNMImage
from panda3d.core import Shader, TextureStage, TexGenAttrib
from panda3d.core import GeoMipTerrain
from panda3d.core import Camera

from shapes import Sphere, Box


class Terrain(NodePath):

    def __init__(self):
        super().__init__(BulletRigidBodyNode('terrain'))
        self.heightmap = 'terrains/heightmap.png'
        self.height = 20
        self.node().set_mass(0)
        self.set_collide_mask(BitMask32.bit(1))
        shape = BulletHeightfieldShape(base.loader.load_texture(self.heightmap), self.height, ZUp)
        shape.set_use_diamond_subdivision(True)
        self.node().add_shape(shape)
        self.generate_terrain()

    def generate_terrain(self):
        img = PNMImage(Filename(self.heightmap))
        self.terrain = GeoMipTerrain('geomip_terrain')
        self.terrain.set_heightfield(self.heightmap)
        self.terrain.set_border_stitching(True)
        self.terrain.set_block_size(8)
        self.terrain.set_min_level(2)
        self.terrain.set_focal_point(base.camera)
        self.terrain.setBruteforce("True")

        size_x, size_y = img.get_size()
        x = (size_x - 1) / 2
        y = (size_y - 1) / 2
        # x = size_x / 2 - 0.5
        # y = size_y / 2 - 0.5

        pos = Point3(-x, -y, -(self.height / 2))
        self.root = self.terrain.get_root()
        self.root.set_sz(self.height)
        self.root.set_pos(pos)
        self.terrain.generate()
        self.root.reparent_to(self)

        shader = Shader.load(Shader.SL_GLSL, 'shaders/terrain_v.glsl', 'shaders/terrain_f.glsl')
        self.root.set_shader(shader)

        for i, file_name in enumerate(['grass_02.png', 'grass_01.jpg']):
            ts = TextureStage(f'ts{i}')
            ts.set_sort(i)
            self.root.set_shader_input(f'tex_ScaleFactor{i}', 20)
            tex = base.loader.load_texture(f'textures/{file_name}')
            self.root.set_texture(ts, tex)


class Building(NodePath):

    def __init__(self):
        super().__init__(BulletRigidBodyNode('building'))
        box = Box(20, 20, 20).create()
        box.reparent_to(self)

        end, tip = box.get_tight_bounds()
        size = tip - end
        shape = BulletBoxShape(size / 2)
        self.node().add_shape(shape)
        self.set_collide_mask(BitMask32.bit(1))

        tex = base.loader.load_texture('textures/tile_01.jpg')
        self.set_texture(tex)


class EnvironmentMapMixin:

    def generate_cubemap(self, img_path, radius):
        sphere = Sphere(radius=radius).create()

        ts = TextureStage.get_default()
        sphere.set_tex_gen(ts, TexGenAttrib.M_world_cube_map)
        sphere.set_tex_hpr(ts, (0, 180, 0))
        sphere.set_tex_scale(ts, (1, -1))

        sphere.set_bin('background', 0)
        sphere.set_depth_write(False)
        sphere.set_light_off()
        sphere.set_material_off()

        imgs = base.loader.load_cube_map(f'textures/{img_path}/img_#.png')
        sphere.set_texture(imgs)

        return sphere

    def generate_spheremap(self, img_path, radius):
        sphere = Sphere(radius=radius).create()

        sphere.set_bin('background', 0)
        sphere.set_depth_write(False)
        sphere.set_light_off()
        sphere.set_material_off()

        if img_path:
            tex = base.loader.load_texture(f'textures/{img_path}')
            self.set_texture(tex)

        return sphere


class BaseSky(EnvironmentMapMixin, NodePath):

    def __init__(self, img_path=None, radius=500, pos_z=150, **kwargs):
        super().__init__(PandaNode('skybox_root'))
        self.setup_sky(img_path, radius, pos_z, **kwargs)

    def setup_sky(self, img_path, radius, pos_z, **kwargs):
        self.sky, update = self.make_skybox(img_path, radius, **kwargs)

        self.sky.set_pos(0, 0, pos_z)
        self.sky.reparent_to(self)
        base.task_mgr.add(update, 'skybox_follow')


class SphereMapSky(BaseSky):
    """A skybox using a sphere map (a single texture,
       such as an equidistant cylindrical projection).

        Features:
            - Since only a single texture image is required,
              it offers the simplest asset management and implementation.
            - Texture distortion and seams are likely to appear near
              the zenith (directly above) and nadir (directly below).
    """

    def make_skybox(self, img_path, radius, **kwargs):
        sky = self.generate_spheremap(img_path, radius)
        return sky, self.update_pos

    def update_pos(self, task):
        self.set_pos(base.camera.get_pos(self.get_parent()))
        return task.cont


class CubeMapSkyBox(BaseSky):
    """A skybox using a cube map (6-sided texture).

        Features:
            - It renders sharply with absolutely no distortion,
              no matter which direction you look in (360 degrees).
    """

    def make_skybox(self, img_path, radius, **kwargs):
        sky = self.generate_cubemap(img_path, radius)
        return sky, self.update_pos

    def update_pos(self, task):
        self.set_pos(base.camera.get_pos(self.get_parent()))
        return task.cont


class DisplayRegionSkyBox(BaseSky):
    """A skybox that renders using a dedicated DisplayRegion separate from the camera.

        Features:
            - It is not affected by the main camera's far clip
              (rendering distance limit) or Z-buffer conflicts,
              ensuring the most stable performance even in vast fields.
            - When discarding or switching, must call `remove_display_region` and
              restore the main camera's clear color.
    """

    def make_skybox(self, img_path, radius, **kwargs):
        self.skybox_region = base.win.make_display_region(0, 1, 0, 1)
        cam = Camera('skybox_cam')
        self.skybox_cam = NodePath(cam)

        # Set custom lens so as to make sky follow character.
        self.skybox_cam.node().set_lens(base.camLens)
        self.skybox_cam.reparent_to(self)
        self.skybox_region.set_camera(self.skybox_cam)
        self.skybox_region.set_sort(-1000)
        base.camNode.get_display_region(0).set_clear_color_active(False)

        sky = self.generate_cubemap(img_path, radius)
        return sky, self.update_rot

    def update_rot(self, task):
        """Copy the orientation of the parent (scene) camera.
        """
        self.skybox_cam.set_hpr(base.camera.get_hpr(self.get_parent()))
        return task.cont


class ShaderSkyBox(BaseSky):
    """A skybox created using procedural rendering with GLSL shaders.

        Features:
            - Requires no texture memory and exhibits absolutely no degradation due to resolution.
            - Allows for the flexible incorporation of dynamic effects,
              such as moving clouds and changes in sky color over time.
            - When using elapsed time (osg_FrameTime) in noise calculations,
              be mindful of floating-point precision issues.
    """

    def make_skybox(self, img_path, radius, **kwargs):
        sphere = self.generate_spheremap(img_path, radius)

        sun_dir = kwargs.get('sun_dir')
        shader = Shader.load(Shader.SL_GLSL, 'shaders/sky_v.glsl', 'shaders/sky_f.glsl')
        sphere.set_shader(shader)
        sphere.set_shader_input('sun_direction', sun_dir.normalized())
        return sphere, self.update_pos

    def update_pos(self, task):
        self.set_pos(base.camera.get_pos(self.get_parent()))
        return task.cont


class Scene(NodePath):

    def __init__(self):
        super().__init__(PandaNode('scene'))
        self.ground = Terrain()

        self.ground.reparent_to(self)
        base.world.attach(self.ground.node())
        self.ground.set_z(-12)

        self.building = Building()
        self.building.reparent_to(self)
        base.world.attach(self.building.node())
        self.building.set_pos(Point3(-18.0243, -52.54451, -12.036247))

    def make_cubemap_skybox(self, img_path, radius=500, pos_z=150):
        self.skybox = CubeMapSkyBox(img_path, radius, pos_z)
        self.skybox.reparent_to(self)

    def make_display_region_skybox(self, img_path, radius=500, pos_z=150):
        # Do not be parented to base.render
        self.skybox = DisplayRegionSkyBox(img_path, radius, pos_z)

    def make_sphere_sky(self, img_path, radius=500, pos_z=150):
        self.skybox = SphereMapSky(img_path, radius, pos_z)
        self.skybox.reparent_to(self)

    def make_shader_sky(self, radius=200, pos_z=0):
        sun_dir = Vec3(0.5, 0.8, 0.4)
        self.skybox = ShaderSkyBox(None, radius, pos_z, sun_dir=sun_dir)
        self.skybox.reparent_to(self)