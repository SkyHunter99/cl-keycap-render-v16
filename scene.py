# Adegan: satu tombol keyboard aus (keycap) untuk render 1 frame diam.
# Pemakaian: blender -b -P scene.py -- <out.png>
import sys, math, bpy

out = sys.argv[sys.argv.index("--") + 1]

def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hexcol(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), 1.0)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = "CYCLES"
scn.cycles.device = "CPU"
scn.cycles.samples = 64
scn.render.resolution_x = 2000
scn.render.resolution_y = 2000
scn.render.resolution_percentage = 100
scn.render.film_transparent = True
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_mode = "RGBA"
scn.render.filepath = out

def mat(name, hexv, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = hexcol(hexv)
    bsdf.inputs["Roughness"].default_value = rough
    return m

navy = mat("Navy", "#101B45", 0.35)
gold = mat("Gold", "#E9B522", 0.3)

# Badan tombol: kubus dibulatkan
bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0, 0, 0))
key = bpy.context.active_object
key.scale = (1.0, 1.0, 0.45)
bpy.ops.object.transform_apply(scale=True)
bev = key.modifiers.new("Bevel", "BEVEL")
bev.width = 0.22
bev.segments = 8
key.data.materials.append(navy)
bpy.ops.object.shade_smooth()

# Permukaan cekung karena ditekan berulang: boolean dengan bola besar
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.25, location=(0, 0, 1.95))
dish = bpy.context.active_object
bool_mod = key.modifiers.new("Aus", "BOOLEAN")
bool_mod.operation = "DIFFERENCE"
bool_mod.object = dish
bpy.context.view_layer.objects.active = key
bpy.ops.object.modifier_apply(modifier="Bevel")
bpy.ops.object.modifier_apply(modifier="Aus")
bpy.data.objects.remove(dish, do_unlink=True)

# Tanda "/" emas di permukaan
bpy.ops.object.text_add(location=(0, 0, 0.92))
txt = bpy.context.active_object
txt.data.body = "/"
txt.data.size = 1.5
txt.data.extrude = 0.02
txt.rotation_euler = (0, 0, 0)
txt.scale = (1.0, 1.0, 1.0)
txt.data.materials.append(gold)
bpy.ops.object.convert(target="MESH")
txt = bpy.context.active_object
txt.location = (-0.42, -0.48, 0.92)

# Kamera dan cahaya
bpy.ops.object.camera_add(location=(0, -6.4, 4.6), rotation=(math.radians(55), 0, 0))
cam = bpy.context.active_object
bpy.context.scene.camera = cam
for loc, energy in (((4, -4, 6), 1200), ((-5, -3, 4), 500)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    lamp = bpy.context.active_object
    lamp.data.energy = energy
    lamp.data.size = 4
bpy.ops.object.light_add(type="SUN", location=(0, 0, 8))
bpy.context.active_object.data.energy = 2.5

bpy.ops.render.render(write_still=True)
print("SELESAI", out)
