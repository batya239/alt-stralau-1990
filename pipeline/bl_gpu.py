import bpy
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='METAL';p.get_devices()
print(bpy.app.version_string,[(d.name,d.type) for d in p.devices])
