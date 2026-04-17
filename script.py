import bpy
import math as m
import random
import bpy_extras

class Render:
    def __init__(self):
        # 场景
        self.scene = bpy.data.scenes['Scene']
        self.camera = bpy.data.objects['Camera']
        self.axis = bpy.data.objects['Main Axis']
        self.light_1 = bpy.data.objects['Light1']
        self.light_2 = bpy.data.objects['Light2']

        # 目标物体（必须在Blender里存在）
        self.obj_names = ['FPV']
        self.objects = self.create_objects()

        # 相机参数
        self.camera_d_limits = [0.5, 1.5]
        self.beta_limits = [80, -80]
        self.gamma_limits = [0, 360]

        # 输出路径（自己改！！）
        self.images_filepath = '/home/maverick/桌面/blender_yolo/Data/images'
        self.labels_filepath = '/home/maverick/桌面/blender_yolo/Data/labels'

        # 渲染参数
        self.xpix = 640
        self.ypix = 640
        self.samples = 32

        self.scene.render.resolution_x = self.xpix
        self.scene.render.resolution_y = self.ypix
        self.scene.render.resolution_percentage = 100
    # ------------------------
    # 创建对象列表
    def create_objects(self):
        objs = []
        for name in self.obj_names:
            objs.append(bpy.data.objects[name])
        return objs

    # ------------------------
    def set_camera(self):
        self.axis.location = (0, 0, 0)
        self.camera.location = (0, 0, 3)

    # ------------------------
    def calculate_n_renders(self, rot_step):
        d_steps = int((self.camera_d_limits[1] - self.camera_d_limits[0]) / 0.2)
        beta_steps = int((self.beta_limits[0] - self.beta_limits[1]) / rot_step)
        gamma_steps = int(360 / rot_step)
        return d_steps * beta_steps * gamma_steps

    # ------------------------
    def render_blender(self, count):
        self.scene.render.filepath = f"{self.images_filepath}/{count}.png"
        bpy.ops.render.render(write_still=True)

    # ------------------------
    # 核心：生成YOLO标签
    def get_all_coordinates(self):
        result = ""

        for i, obj in enumerate(self.objects):
            coords = self.get_bbox(obj)
            if coords:
                result += f"{i} {coords[0]} {coords[1]} {coords[2]} {coords[3]}\n"

        return result

    # ------------------------
    def get_bbox(self, obj):
        scene = self.scene
        cam = self.camera

        coords_2d = []

        for v in obj.bound_box:
            world_coord = obj.matrix_world @ m.Vector(v)
            co_2d = bpy_extras.object_utils.world_to_camera_view(scene, cam, world_coord)

            coords_2d.append((co_2d.x, co_2d.y))

        xs = [c[0] for c in coords_2d]
        ys = [c[1] for c in coords_2d]

        if max(xs) < 0 or min(xs) > 1 or max(ys) < 0 or min(ys) > 1:
            return None

        x_min = max(min(xs), 0)
        x_max = min(max(xs), 1)
        y_min = max(min(ys), 0)
        y_max = min(max(ys), 1)

        x_center = (x_min + x_max) / 2
        y_center = (y_min + y_max) / 2
        width = x_max - x_min
        height = y_max - y_min

        return (x_center, y_center, width, height)

    # ------------------------
    def main_rendering_loop(self, rot_step):
        n_renders = self.calculate_n_renders(rot_step)
        print("Total:", n_renders)

        render_counter = 0

        dmin = int(self.camera_d_limits[0] * 10)
        dmax = int(self.camera_d_limits[1] * 10)

        for d in range(dmin, dmax, 2):
            self.camera.location = (0, 0, d / 10)

            min_beta = (-1)*self.beta_limits[0] + 90
            max_beta = (-1)*self.beta_limits[1] + 90

            for beta in range(min_beta, max_beta, rot_step):
                beta_r = (-1)*beta + 90

                for gamma in range(0, 360, rot_step):
                    render_counter += 1

                    self.axis.rotation_euler = (
                        m.radians(beta_r),
                        0,
                        m.radians(gamma)
                    )

                    # 随机光照
                    self.light_1.data.energy = random.randint(5, 30)
                    self.light_2.data.energy = random.randint(5, 20)

                    # 渲染
                    self.render_blender(render_counter)

                    # 标签
                    coords = self.get_all_coordinates()
                    with open(f"{self.labels_filepath}/{render_counter}.txt", "w") as f:
                        f.write(coords)

                    print(f"{render_counter}/{n_renders}")

# ------------------------
# 主入口（必须有！）
if __name__ == "__main__":
    r = Render()
    r.set_camera()
    r.main_rendering_loop(rot_step=20)