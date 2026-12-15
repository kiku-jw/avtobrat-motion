import sys,os,numpy as np,bpy as b
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from studio import *
def extract(path,obs,matmap):
 dg=b.context.evaluated_depsgraph_get();dg.update()
 count=0
 with open(path,'wb') as f:
  for o in obs:
   if o.type!='MESH':continue
   o=o.evaluated_get(dg);me=o.to_mesh()
   mats=np.array([matmap[x.name] for x in me.materials],'<u4')
   if not len(me.polygons):continue
   me.calc_loop_triangles()
   ntri=len(me.loop_triangles);count+=ntri
   vs=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',vs)
   vi=np.empty(ntri*3,'i');me.loop_triangles.foreach_get('vertices',vi)
   li=np.empty(ntri*3,'i');me.loop_triangles.foreach_get('loops',li)
   ns=np.empty(len(me.loops)*3,'f');me.corner_normals.foreach_get('vector',ns)
   mi=np.empty(ntri,'i');me.loop_triangles.foreach_get('material_index',mi)
   m=np.array(o.matrix_world,dtype='f')
   v=vs.reshape(-1,3)[vi]@m[:3,:3].T+m[:3,3];n=ns.reshape(-1,3)[li]@np.linalg.inv(m[:3,:3])
   n=n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
   a=np.zeros((ntri*3,8),'f');a[:,:3]=v;a[:,3]=np.repeat(mats[mi],3);a[:,4:7]=n
   a[:,7]=1
   a.tofile(f)
   o.to_mesh_clear()
 print(path,count,flush=True)
def car():
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.wm.obj_import(filepath=str(here/'assets/car/bmw.obj'))
 objects=list(b.context.selected_objects)
 trans=Matrix.Scale(.00737,4)@Matrix.Translation((-22.205,-2.164,5.98))
 for o in objects:
  o.matrix_world=trans@o.matrix_world
 b.ops.object.transform_apply(location=True,rotation=True,scale=True)
 # New, slightly taller sidewalls. Keep the rubber in contact with the floor.
 for o in objects:
  if not (o.name.startswith('Tire') or o.name.startswith('Brake')):continue
  bb=[V(x) for x in o.bound_box];center=sum(bb,V((0.,0.,0.)))/8
  x=1.238 if center.x>0 else -1.428
  z=.337 if center.y>0 else .342
  mm=Matrix.Translation((x,0,z))@Matrix.Diagonal((.88,1,.88,1))@Matrix.Translation((-x,0,-z))
  if 'TireRubber' in o.name:
   for p in o.data.vertices:
    v=p.co
    k=1.-.12*(1-smooth((hypot(v.x-x,v.z-z)-.295)/.05));v.x=x+(v.x-x)*k;v.z=z+(v.z-z)*k
  else:o.data.transform(mm)
 mnames='CarShellNew BMWWhite BMWBlack BMWSilver BMWBlue Brake BlackPlastic Chrome ChromeMatte Glass HeadlightGlass HeadLightGlass HeadLightAngelEye HeadlightChrome HeadlightMatte Interior interiorRoof Material MatteBlack Mirror Plate Tailight TireRubber'.split()
 mapping={m:i for i,m in enumerate(mnames)}
 b.context.view_layer.update()
 extract('assets/auto.bin',objects,mapping)
 print(mapping)
if __name__=='__main__':car()
