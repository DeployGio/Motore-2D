"""Render di un film sul PC di Gio (scheda grafica), invece che su GitHub. Con Blender 5:
  blender -b --factory-startup -P attrezzi/regioni3d/pc.py -- <film> <pezzo> <pezzi> <cartella> <largo>
Si lanciano 2-3 pezzi insieme (pezzi=3, pezzo=0,1,2), stessa cartella: i fotogrammi gia' fatti si saltano. Poi ffmpeg unisce %05d.jpg a 30 fps."""
import sys,os,runpy,bpy
a=sys.argv[sys.argv.index('--')+1:]; Q=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(Q,'film',a[0]); sys.path[:0]=[F,os.path.join(Q,'film','drago-bianco')]
import colora3d as c
vecchia=c.scena
def scena(res,camp=12):
    cam=vecchia(res,camp); p=bpy.context.preferences.addons['cycles'].preferences; ok=''
    for tipo in ('OPTIX','CUDA','HIP','ONEAPI'):
        try: p.compute_device_type=tipo; p.get_devices()
        except Exception: continue
        d=[x for x in p.devices if x.type==tipo]
        if d:
            for x in p.devices: x.use=x.type==tipo
            ok=tipo; break
    if ok: bpy.context.scene.cycles.device='GPU'; bpy.context.scene.cycles.denoising_use_gpu=True
    print('SCHEDA:',ok or 'nessuna, uso la CPU',flush=True); return cam
c.scena=scena; sys.argv=['film.py']+a[1:]; runpy.run_path(os.path.join(F,'film.py'),run_name='__main__')
