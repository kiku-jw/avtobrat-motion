"""Studio, true perspective product cameras and material constructors."""
import bpy as b
from math import *
from mathutils import Vector as V,Quaternion as Q, Matrix
import os,sys,time,random
from pathlib import Path
here=Path(__file__).resolve().parents[2]
os.chdir(here)
def sat(x):return max(0.0,min(1.0,x))
def mix(a,c,t):return a+(c-a)*t
def smooth(t):t=sat(t);return t*t*(3-2*t)
def ease(t):t=sat(t);return t**3*(t*(t*6-15)+10)
def ramp(t,a,c):return smooth((t-a)/(c-a))
def powerout(t,n=3):return 1-(1-sat(t))**n
def rads(deg):return deg*pi/180.
def rgba(c):
 if isinstance(c,str):
  c=c.lstrip('#')
  return tuple(pow((int(c[t:t+2],16)/255.+.055)/1.055,2.4) for t in [0,2,4])+(1.,)
 if isinstance(c,(int,float)):return (c,c,c,1.)
 return tuple(c[:3])+(1.,)
def mat(name,base=.1,metal=0.,rough=.3,coat=0.,em=None,lum=0.,ior=1.5):
 m=b.data.materials.get(name) or b.data.materials.new(name)
 m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
 nd=nt.nodes.new('ShaderNodeBsdfPrincipled')
 nd.name='P'
 for k,val in (('Base Color',rgba(base)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',.104),('IOR',ior),('Emission Strength',lum)):nd.inputs[k].default_value=val
 if em!=None:nd.inputs['Emission Color'].default_value=rgba(em)
 out=nt.nodes.new('ShaderNodeOutputMaterial');out.name='OUT';out.location=(380,0);nt.links.new(nd.outputs[0],out.inputs[0])
 return m
def node(m,kind,**knobs):
 n=m.node_tree.nodes.new('ShaderNode'+kind)
 for k,x in knobs.items():n.inputs[k.replace('_',' ')].default_value=x
 return n
def link(m,A,a,B,bb):m.node_tree.links.new(A.outputs[a],B.inputs[bb])
def bump(m,scale=72.,strength=.12,distance=.0001):
 n=node(m,'TexNoise',Scale=scale,Detail=2.3,Roughness=.57)
 coords=node(m,'TexCoord');link(m,coords,'Object',n,'Vector')
 g=node(m,'Bump',Strength=strength,Distance=distance);link(m,n,'Fac',g,'Height');link(m,g,'Normal',m.node_tree.nodes['P'],'Normal');return n
def gradient(m,n,inp,low=.001,hi=.9,A=.2,B=.8):
 g=node(m,'ValToRGB');g.color_ramp.elements[0].position=A; g.color_ramp.elements[1].position=B
 g.color_ramp.elements[0].color=rgba(low);g.color_ramp.elements[1].color=rgba(hi);g.color_ramp.interpolation='EASE'
 link(m,n,inp,g,'Fac');return g
def thin_glass(name,tint=.92,reflect=1.46,rough=.06):
 m=mat(name,.18,0.,rough);p=m.node_tree.nodes.get('P');p.inputs['Base Color'].default_value=rgba(.008)
 p.inputs['Metallic'].default_value=.98
 p.inputs['Base Color'].default_value=rgba(.92)
 f=node(m,'Fresnel',IOR=reflect);t=node(m,'BsdfTransparent',Color=rgba(tint))
 x=node(m,'MixShader');link(m,f,0,x,0);link(m,t,0,x,1);link(m,p,0,x,2);link(m,x,0,m.node_tree.nodes.get('OUT'),0);return m
def mesh(name,verts,faces,material=None,smooth=False):
 d=b.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
 o=b.data.objects.new(name,d);b.context.scene.collection.objects.link(o)
 if material:d.materials.append(material)
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
 return o
def empty(name,pt=(0.,0.,0.)):
 ob=b.data.objects.new(name,None);b.context.scene.collection.objects.link(ob);ob.location=pt;return ob
def aim(ob,tgt,roll=0.):
 r=(V(tgt)-ob.location).to_track_quat('-Z','Y');ob.rotation_mode='QUATERNION';ob.rotation_quaternion=r@Q((0,0,1),rads(roll))
def soft(name,pt,tgt,w,h,power,col=(1.,1.,1.),roll=0,spec=1,camera=False):
 l=b.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=power;l.color=col
 ob=b.data.objects.new(name,l);b.context.scene.collection.objects.link(ob);ob.location=pt;aim(ob,tgt,roll);ob.visible_glossy=bool(spec);ob.visible_camera=camera;return ob
def cam(tgt,az,el,span,lens=48.,x=.5,y=.5,roll=0.,dof=0.,foff=0.):
 sc=b.context.scene;ob=sc.camera
 a=rads(az);e=rads(el);dist=lens*span/36.
 ob.location=V(tgt)+V((-cos(a)*cos(e),-sin(a)*cos(e),sin(e)))*dist;aim(ob,tgt,roll)
 ob.data.lens=lens;ob.data.shift_x=.5-x;ob.data.shift_y=(y-.5)*1.25
 ob.data.dof.use_dof=(dof>0.0)
 ob.data.dof.focus_distance=dist+foff
 if dof>0:ob.data.dof.aperture_fstop=dof;ob.data.dof.aperture_blades=7
 return ob
def setup(w=540,samples=12,amb=(.05,.05,.05),exposure=0.,contrast='AgX - Medium High Contrast'):
 sc=b.context.scene
 sc.render.engine='CYCLES';cc=sc.cycles
 pref=b.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='METAL';pref.get_devices()
 for dv in pref.devices:dv.use=dv.type=='METAL'
 if any(d.use for d in pref.devices): cc.device='GPU'
 cc.samples=samples;cc.use_adaptive_sampling=True;cc.adaptive_threshold=.042 if samples>=20 else .075
 cc.adaptive_min_samples=max(4,int(samples*.30));cc.use_denoising=True
 cc.denoising_input_passes='RGB_ALBEDO_NORMAL'
 cc.denoiser='OPENIMAGEDENOISE';cc.use_preview_denoising=False
 cc.max_bounces=5;cc.diffuse_bounces=1;cc.glossy_bounces=4;cc.transmission_bounces=3;cc.transparent_max_bounces=9
 cc.caustics_reflective=False;cc.caustics_refractive=False;cc.blur_glossy=.54
 cc.sample_clamp_indirect=3.8
 sc.render.use_persistent_data=True
 sc.render.fps=30;sc.frame_start=1;sc.frame_end=900
 sc.render.resolution_percentage=100;sc.render.resolution_x=w;sc.render.resolution_y=round(w*1.25)
 sc.render.film_transparent=True
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=14
 sc.view_settings.view_transform='AgX';sc.view_settings.look=contrast;sc.view_settings.exposure=exposure
 world=b.data.worlds.new('Cyclorama');world.use_nodes=True;wbg=world.node_tree.nodes.get('Background')
 wbg.inputs[0].default_value=rgba(amb);wbg.inputs[1].default_value=1.;sc.world=world
 d=b.data.cameras.new('Gate 4x5');d.sensor_fit='HORIZONTAL';d.sensor_width=36.;d.clip_start=.005;d.clip_end=500.
 o=b.data.objects.new('Camera',d);sc.collection.objects.link(o);sc.camera=o
 return sc
def render(path):
 sc=b.context.scene;t0=time.monotonic()
 sc.render.filepath=str(here/path);b.ops.render.render(write_still=True)
 print('RENDERED',path,'in',round(time.monotonic()-t0,2),flush=True)
def floor(size,fade1,fade2,base,rough,metal,scale=38.,strength=.17,dist=.001):
 m=mat('Ground',base,metal,rough);p=m.node_tree.nodes.get('P')
 n=bump(m,scale,strength,dist)
 ra=gradient(m,n,'Fac',rough-.075,rough+.15,.19,.78);link(m,ra,'Color',p,'Roughness')
 v=node(m,'NewGeometry');d=node(m,'VectorMath');d.operation='LENGTH';link(m,v,'Position',d,0)
 f=node(m,'MapRange',From_Min=fade1,From_Max=fade2,To_Min=0.,To_Max=1.);f.interpolation_type='SMOOTHSTEP';link(m,d,'Value',f,'Value')
 t=node(m,'BsdfTransparent');x=node(m,'MixShader');link(m,f,0,x,0);link(m,p,0,x,1);link(m,t,0,x,2);link(m,x,0,m.node_tree.nodes.get('OUT'),0)
 o=mesh('Studio floor',[(-size,-size,0),(size,-size,0),(size,size,0),(-size,size,0)],[(0,1,2,3)],m)
 return o
def box(name,pt,sz,m,bev=.0,segments=3):
 x,y,z=[d*.5 for d in sz]
 o=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m);o.location=pt
 if bev>0:
  mod=o.modifiers.new('Fillet','BEVEL');mod.width=bev;mod.segments=segments;mod.harden_normals=True
 return o
