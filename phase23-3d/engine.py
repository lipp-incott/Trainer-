"""Original Trainer Log 3D character, equipment and biomechanical motion prototype.
Run within Blender 4.3+: blender -b -t 6 -P engine.py -- bench --preview
No external meshes, textures, rigs, animation or reference repository code.
Coordinates: metres, +Z up, +X character left, -Y anterior.
"""
import bpy, math, sys, json, os, time, argparse
from mathutils import Vector, Matrix, Quaternion
from pathlib import Path
from math import sin,cos,pi,sqrt
import numpy as np
ROOT=Path(__file__).resolve().parent
V=Vector
def vec(*a):return V(a)
def unit(a):return a.normalized() if a.length>1e-8 else V((0,0,1))
def mix(a,b,t):return a.lerp(b,t)
def smooth(t):return t*t*t*(10+t*(-15+6*t))
def phase(t):return smooth(min(1,2*t)) if t<=.5 else smooth(2*(1-t))
def material(name,color,rough=.45,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
def active(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def mesh_obj(name,vertices,faces,mat=None):
 me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
 if mat:o.data.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
 return o
def ellipsoid(name,c,scale,axes=None,mat=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=c);o=bpy.context.object;o.name=name;o.scale=scale
 if axes:o.rotation_mode='QUATERNION';o.rotation_quaternion=axes
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if mat:o.data.materials.append(mat)
 for p in o.data.polygons:p.use_smooth=True
 return o
def loft(name,points,sections,n=32,ref=V((0,-1,0))):
 # Variable cross sections, oval radii oriented along an authored centerline.
 vs=[];fs=[]
 for j,(P,rr) in enumerate(zip(points,sections)):
  tangent=unit(points[min(len(points)-1,j+1)]-points[max(0,j-1)])
  r=unit(ref-tangent*ref.dot(tangent));u=unit(tangent.cross(r))
  for k in range(n):
   th=2*pi*k/n;pt=P+r*(rr[0]*cos(th))+u*(rr[1]*sin(th));vs.append(tuple(pt))
 for j in range(len(points)-1):
  for k in range(n):fs.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
 fs.append(tuple(reversed(range(n))));fs.append(tuple((len(points)-1)*n+k for k in range(n)))
 return mesh_obj(name,vs,fs)
def segment_loft(name,a,b,profile,ref=V((0,-1,0))):
 return loft(name,[mix(a,b,t) for t,_,_ in profile],[(r,d) for _,r,d in profile],ref=ref)
def muscle(name,a,b,width,depth):
 return ellipsoid(name,mix(a,b,.5),(width,depth,(b-a).length*.58),V((0,0,1)).rotation_difference(unit(b-a)))
def box(name,loc,scale,mat,bevel=.02):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(mat)
 if bevel:
  m=o.modifiers.new('Rounded edges','BEVEL');m.width=bevel;m.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def cylinder(name,loc,r,depth,axis,mat,verts=48):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc);o=bpy.context.object;o.name=name;o.rotation_mode='QUATERNION';o.rotation_quaternion=V((0,0,1)).rotation_difference(unit(V(axis)));o.data.materials.append(mat)
 for p in o.data.polygons:p.use_smooth=True
 b=o.modifiers.new('Edge chamfer','BEVEL');b.width=min(.008,depth*.15);b.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
# Proportion definition is independent of any exercise recipe.
HIPS=V((0,0,.96));CHEST=V((0,0,1.43));NECK=V((0,0,1.54));HEAD=V((0,-.008,1.67))
L_UP=.303; L_FORE=.265; L_THIGH=.432; L_SHIN=.424
REST={'pelvis':(V((0,0,.885)),HIPS),'spine':(HIPS,V((0,0,1.20))),'chest':(V((0,0,1.20)),CHEST),'neck':(CHEST,NECK),'head':(NECK,V((0,0,1.77)))}
for sg,side in [(1,'L'),(-1,'R')]:
 sh=V((sg*.205,0,1.435));el=sh+V((sg*L_UP,0,0));wr=el+V((sg*L_FORE,0,0))
 hp=V((sg*.104,0,.96));kn=hp+V((0,0,-L_THIGH));an=kn+V((0,0,-L_SHIN))
 REST.update({f'upper.{side}':(sh,el),f'fore.{side}':(el,wr),f'hand.{side}':(wr,wr+V((sg*.12,0,0))),f'thigh.{side}':(hp,kn),f'shin.{side}':(kn,an),f'foot.{side}':(an,an+V((0,-.16,-.035)))})
def build_character():
 pieces=[]
 # Connected surface from sculpted cross-section landmarks, not a collection of rigid capsules.
 z=[.86,.90,.96,1.02,1.09,1.16,1.23,1.30,1.36,1.41,1.46,1.51]
 widths=[.105,.16,.176,.173,.155,.145,.152,.182,.207,.212,.182,.105]
 depths=[.081,.112,.121,.113,.097,.096,.108,.119,.133,.122,.105,.078]
 pieces.append(loft('torso',[V((0,.008 if q<1.12 else .015,q)) for q in z],list(zip(depths,widths)),48))
 pieces.append(ellipsoid('neck',(0,.004,1.53),(.065,.068,.115)))
 pieces.append(ellipsoid('cranium',(0,.002,1.674),(.091,.094,.121)))
 pieces.append(ellipsoid('jaw',(0,-.025,1.617),(.069,.072,.070)))
 pieces.append(ellipsoid('chin',(0,-.063,1.589),(.044,.040,.027)))
 pieces.append(ellipsoid('nose',(0,-.097,1.657),(.022,.030,.042)))
 for sg,side in [(1,'L'),(-1,'R')]:
  pieces.append(ellipsoid('ear',(sg*.088,.001,1.657),(.019,.026,.040)))
  pieces.append(ellipsoid('brow',(sg*.034,-.077,1.695),(.034,.024,.017)))
  # Surface relief from hand-designed chest, deltoid, lat, glute and leg muscle volumes.
  pieces.append(ellipsoid('pectoral',(sg*.103,-.092,1.363),(.109,.059,.077),Quaternion((0,1,0),sg*.10)))
  pieces.append(ellipsoid('lat',(sg*.132,.077,1.27),(.073,.053,.16),Quaternion((0,1,0),sg*.20)))
  pieces.append(ellipsoid('glute',(sg*.102,.081,.962),(.103,.073,.110)))
  sh,el=REST['upper.'+side]; wr=REST['fore.'+side][1]; hp,kn=REST['thigh.'+side]; an=REST['shin.'+side][1]
  pieces.append(ellipsoid('deltoid',sh+V((sg*.022,0,0)),(.095,.072,.090)))
  pieces.append(segment_loft('upper arm',sh,el,[(0,.062,.067),(.15,.074,.069),(.42,.063,.057),(.70,.047,.043),(1,.038,.039)]))
  pieces.append(ellipsoid('biceps',mix(sh,el,.48)+V((0,-.030,0)),(.108,.045,.047)))
  pieces.append(ellipsoid('triceps',mix(sh,el,.45)+V((0,.026,0)),(.102,.043,.049)))
  pieces.append(segment_loft('forearm',el,wr,[(0,.039,.041),(.22,.053,.043),(.44,.048,.039),(.72,.034,.031),(1,.025,.027)]))
  # Closed athletic grip: separate finger scallops are fused at hand; thumb opposed.
  palm=wr+V((sg*.054,0,0));pieces.append(ellipsoid('palm',palm,(.063,.034,.040)))
  for j in range(4):
   pieces.append(ellipsoid('finger',wr+V((sg*(.091+.007*(1-abs(j-1.5))),-.024,-.026+j*.018)),(.026,.023,.012)))
  pieces.append(ellipsoid('thumb',wr+V((sg*.048,.020,-.032)),(.034,.024,.017)))
  pieces.append(segment_loft('thigh',hp,kn,[(0,.098,.094),(.18,.112,.101),(.42,.100,.091),(.70,.069,.068),(1,.049,.052)]))
  pieces.append(ellipsoid('quadriceps',mix(hp,kn,.39)+V((0,-.043,.018)),(.075,.069,.172),Quaternion((0,1,0),sg*.07)))
  pieces.append(ellipsoid('hamstring',mix(hp,kn,.44)+V((0,.039,.013)),(.074,.055,.151)))
  pieces.append(ellipsoid('patella',kn+V((0,-.034,0)),(.045,.032,.051)))
  pieces.append(segment_loft('shin',kn,an,[(0,.049,.047),(.18,.063,.055),(.36,.074,.059),(.57,.060,.046),(.78,.038,.034),(1,.029,.029)]))
  pieces.append(ellipsoid('calf',mix(kn,an,.35)+V((0,.034,0)),(.060,.053,.132)))
  pieces.append(ellipsoid('heel',an+V((0,.022,-.035)),(.044,.059,.043)))
  pieces.append(ellipsoid('foot',an+V((0,-.090,-.036)),(.050,.130,.040)))
 # Select only original body geometry, union by voxelization to yield a connected surface.
 bpy.ops.object.select_all(action='DESELECT')
 for o in pieces:o.select_set(True)
 bpy.context.view_layer.objects.active=pieces[0];bpy.ops.object.join();body=bpy.context.object;body.name='TL anatomical shell v0.1'
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 mod=body.modifiers.new('Sculpt union','REMESH');mod.mode='VOXEL';mod.voxel_size=.007;mod.use_smooth_shade=True
 bpy.ops.object.modifier_apply(modifier=mod.name)
 sm=body.modifiers.new('Surface relaxation','SMOOTH');sm.factor=.75;sm.iterations=5;bpy.ops.object.modifier_apply(modifier=sm.name)
 for p in body.data.polygons:p.use_smooth=True
 # Create independent deformation bones; pose is solved in world coordinates for all 17 segments.
 ar=bpy.data.armatures.new('Trainer Log skeleton');rig=bpy.data.objects.new('TL rig v0.1',ar);bpy.context.collection.objects.link(rig);active(rig);bpy.ops.object.mode_set(mode='EDIT')
 for name,(a,b) in REST.items():
  eb=ar.edit_bones.new(name);eb.head=a;eb.tail=b;eb.use_deform=True
 bpy.ops.object.mode_set(mode='OBJECT')
 # Analytic soft weights on a unified mesh. Distance blending limited to adjacent anatomy.
 verts=np.array([tuple(v.co) for v in body.data.vertices]);ids=list(REST);scores=[]
 for name in ids:
  a,b=map(np.array,REST[name]);d=b-a;k=np.clip(((verts-a)*d).sum(1)/(d*d).sum(),0,1)
  ds=np.linalg.norm(verts-(a+k[:,None]*d),axis=1)
  # Core volumes broader and should dominate on torso; limbs taper.
  sigma=.095 if name in ('pelvis','spine','chest') else (.064 if 'thigh' in name else .042)
  if name=='head':sigma=.075
  scores.append(np.exp(-.5*(ds/sigma)**2))
 w=np.array(scores).T
 for i,v in enumerate(verts):
  x,y,z=v
  # Avoid cross-leg influence and head/torso contamination; blend only neighboring structures.
  for j,name in enumerate(ids):
   if name.endswith('.L') and x<-.018:w[i,j]*=.00001
   if name.endswith('.R') and x>.018:w[i,j]*=.00001
   if (name.startswith(('thigh','shin','foot')) and z>1.08) or (name.startswith(('upper','fore','hand')) and z<1.22):w[i,j]*=.00001
   if name.startswith(('upper','fore','hand')) and abs(x)<.14:w[i,j]*=.015
   if name in ('pelvis','spine','chest','neck','head') and abs(x)>.28:w[i,j]*=.000001
   if name in ('pelvis','spine','chest','neck','head') and z<.78:w[i,j]*=.00001
  keep=np.argsort(w[i])[:-3];w[i,keep]=0
  if w[i].sum()<1e-18:w[i,np.argmax(w[i])]=1
  w[i]/=w[i].sum()
 for j,name in enumerate(ids):
  g=body.vertex_groups.new(name=name)
  for i in np.where(w[:,j]>.0001)[0]:g.add([int(i)],float(w[i,j]),'REPLACE')
 body.parent=rig;mod=body.modifiers.new('Skeleton deformation','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
 # Anatomical surface masks assigned from authored rest-coordinate atlas.
 return body,rig
def atlas(body,recipe,mats):
 for m in mats.values():body.data.materials.append(m)
 keys=list(mats)
 # Primary targets have red surface; unhighlighted regions remain silver-gray.
 regions=set(recipe['muscles'])
 for f in body.data.polygons:
  c=f.center;x,y,z=c;ax=abs(x);r='body'
  if z<.155:r='shoe'
  elif .84<z<1.02 and ax<.205:r='shorts'
  elif 'chest' in regions and 1.286<z<1.443 and y<-.077 and .016<ax<.208:r='primary'
  elif 'triceps' in regions and .293<ax<.505 and y>.014 and 1.37<z<1.51:r='primary'
  elif 'deltoids' in regions and .175<ax<.287 and 1.37<z<1.53:r='secondary'
  elif 'quads' in regions and .555<z<.848 and y<-.029 and .04<ax<.215:r='primary'
  elif 'glutes' in regions and .87<z<1.055 and y>.035 and .045<ax<.20:r='primary'
  elif 'hamstrings' in regions and .545<z<.87 and y>.026 and .04<ax<.215:r='primary'
  elif 'back' in regions and 1.085<z<1.44 and y>.045 and ax<.18:r='secondary'
  # Subtle thoracic midline/abdominal relief from geometry, not painted exploding muscles.
  f.material_index=keys.index(r)
def two_bone(a,b,l1,l2,pole):
 v=b-a;d=v.length;u=unit(v);clamp=max(abs(l1-l2)+1e-6,min(l1+l2-1e-6,d));q=(l1*l1-l2*l2+clamp*clamp)/(2*clamp);r=sqrt(max(0,l1*l1-q*q))
 p=pole-a;p=p-u*p.dot(u)
 if p.length<1e-6:p=V((0,1,0))-u*u.y
 return a+u*q+unit(p)*r, max(0,d-l1-l2,abs(l1-l2)-d)
def basis(d,ref):
 d=unit(d);a=ref-d*ref.dot(d)
 if a.length<.0001:a=V((0,1,0))-d*d.y
 if a.length<.0001:a=V((1,0,0))-d*d.x
 a=unit(a);b=unit(d.cross(a));return Matrix((a,b,d)).transposed()
def make_pose(ex,t):
 # torso template from pelvis and torso orientation. Surface and skeleton remain identical across lifts.
 p=phase(t);j={};errors=[];grips=[];foot=[];bar=None
 if ex=='bench':
  pelvis=V((0,-.14,.65));ch=V((0,.33,.66));front=V((0,0,1));lateral=V((1,0,0))
  bar=V((0,.33-.115*p,1.25-.415*p))
 elif ex=='squat':
  pelvis=V((0,.00+.19*p,.945-.350*p));d=unit(V((0,-.34*p,1)));ch=pelvis+d*.47;front=unit(V((0,-d.z,d.y)));lateral=V((1,0,0))
  bar=ch-front*.095+d*.035
 else:
  # Deadlift first pull: hips and knees extend, bar stays close and follows near-vertical path.
  pelvis=V((0,.30*p,.955-.305*p));d=unit(V((0,-.94*p,1-.61*p)));ch=pelvis+d*.47;front=unit(V((0,-d.z,d.y)));lateral=V((1,0,0))
  bar=V((0,-.155,max(.225,ch.z-sqrt(max(.01,.565**2-(ch.y+.155)**2-.06**2))-.054)))
  # Deadlift starts at floor, then rises before returning.
 # For deadlift phase convention invert p so first frame is floor.
 axis=unit(ch-pelvis)
 def core(z):return pelvis+axis*(z-.96)
 for name in ('pelvis','spine','chest','neck','head'):
  a,b=REST[name];j[name]=(core(a.z),core(b.z),front)
 for sg,side in [(1,'L'),(-1,'R')]:
  hip=pelvis+lateral*(sg*.104)
  if ex=='bench':an=V((sg*.225,-.65,.100));kp=V((sg*.28,-.80,.45))
  elif ex=='squat':an=V((sg*.225,-.015,.104));kp=V((sg*.30,-.39,.50))
  else:an=V((sg*.17,.00,.104));kp=V((sg*.21,-.35,.51))
  kn,err=two_bone(hip,an,L_THIGH,L_SHIN,kp);errors.append(err);foot.append(tuple(an))
  j['thigh.'+side]=(hip,kn,front);j['shin.'+side]=(kn,an,front);j['foot.'+side]=(an,an+V((sg*.025,-.158,-.035)),V((0,0,1)))
  sh=ch+lateral*(sg*.205)+axis*.005
  if ex=='bench':
   wr=bar+V((sg*.345,0,-.055));ep=V((sg*.62,.12,.62))
  elif ex=='squat':
   wr=bar+V((sg*.365,.040,-.038));ep=V((sg*.46,.28,.95-.24*p))
  else:
   wr=bar+V((sg*.265,0,.055));ep=V((sg*.35,-.16,.60))
  el,err=two_bone(sh,wr,L_UP,L_FORE,ep);errors.append(err)
  j['upper.'+side]=(sh,el,front);j['fore.'+side]=(el,wr,front)
  handdir=unit(bar+V((wr.x,0,0))-wr)
  j['hand.'+side]=(wr,wr+handdir*.12,V((0,-1,0)))
  grips.append(tuple(bar+V((wr.x,0,0))))
 return j,bar,errors,grips,foot
def pose_rig(rig,j,frame):
 for name,(a,b,ref) in j.items():
  ra,rb=REST[name];restref=V((0,-1,0))
  if name.startswith('foot'):restref=V((0,0,1))
  rot=basis(b-a,ref)@basis(rb-ra,restref).transposed()
  pb=rig.pose.bones[name];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(a)@rot.to_4x4()@rig.data.bones[name].matrix_local.to_3x3().to_4x4()
  pb.keyframe_insert('location',frame=frame);pb.keyframe_insert('rotation_quaternion',frame=frame)
 # Entire rig is baked per frame; each part is independently world-solved.
def equipment(ex,m):
 floor=box('Rubber gym floor',(0,0,-.035),(200,200,.06),m['floor'],.0)
 if ex=='bench':
  # Bench pad and frame; no fake free-space bench contact. Rack stays behind the bar path.
  box('Bench pad',(0,.12,.485),(.31,1.24,.095),m['pad'],.036)
  box('Bench steel rail',(0,.12,.365),(.085,1.13,.09),m['steel'],.009)
  for y in [-.37,.58]:
   box('Bench upright',(0,y,.19),(.085,.08,.36),m['steel'],.008);box('Bench foot',(0,y,.045),(.56,.085,.08),m['steel'],.01)
  for sg in [-1,1]:
   box('Rack upright',(sg*.68,.68,.75),(.065,.065,1.50),m['steel'],.006)
   box('Rack foot',(sg*.68,.50,.04),(.12,.72,.075),m['steel'],.009)
   box('J cup',(sg*.68,.60,1.25),(.09,.20,.055),m['steel'],.008)
 elif ex=='squat':
  for sg in [-1,1]:
   box('Squat rack upright',(sg*.70,.45,.98),(.07,.07,1.96),m['steel'],.008);box('Rack foot',(sg*.70,.28,.04),(.10,.80,.08),m['steel'],.008)
   box('J cup',(sg*.70,.38,1.48),(.10,.20,.055),m['steel'],.008)
 # Actual bar shaft plus sleeves, collars and disk plates, all parented to a single keyframed transform.
 bar=bpy.data.objects.new('Barbell motion root',None);bpy.context.collection.objects.link(bar)
 parts=[cylinder('Bar shaft',(0,0,0),.014,.1+1.24,(1,0,0),m['chrome'])]
 for sg in [-1,1]:
  parts.append(cylinder('Sleeve',(sg*.84,0,0),.025,.42,(1,0,0),m['chrome']))
  for j in range(2):
   x=sg*(.74+.065*j);parts.append(cylinder('Bumper plate',(x,0,0),.225,.060,(1,0,0),m['plate']))
   parts.append(cylinder('Hub',(x+sg*.031,0,0),.054,.008,(1,0,0),m['chrome']))
  parts.append(cylinder('Lock collar',(sg*.88,0,0),.042,.045,(1,0,0),m['chrome']))
 for o in parts:o.parent=bar
 return bar
def studio(ex,preview):
 scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
 sh=scene.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.35;sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=.65;sh.curvature_valley_factor=.35;sh.show_specular_highlight=True;sh.background_type='WORLD';scene.world.color=(.025,.028,.036);sh.show_object_outline=False
 scene.display.render_aa='5';scene.view_settings.view_transform='Standard';scene.view_settings.view_settings if False else None
 scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100
 scene.render.fps=20
 camera=bpy.data.cameras.new('Studio camera');cam=bpy.data.objects.new('Studio camera',camera);bpy.context.collection.objects.link(cam);scene.camera=cam
 if ex=='bench':cam.location=(3.4,-2.0,2.45);target=V((0,.08,.69));camera.ortho_scale=2.62
 else:cam.location=(3.3,-4.4,2.65);target=V((0,.02,.94));camera.ortho_scale=2.65
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camera.type='ORTHO';scene.render.image_settings.file_format='PNG'
 return scene
def main():
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['bench']
 spec=ROOT/'recipes'/f'{args[0]}.json';recipe=json.loads(spec.read_text());ex=recipe['motion'];preview='--preview' in args;stills='--stills' in args
 out=ROOT/'prototypes'/ex;out.mkdir(parents=True,exist_ok=True)
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.world=bpy.data.worlds.new('Charcoal studio')
 body,rig=build_character()
 mats={'body':material('Titanium anatomical surface',(.46,.49,.53),.54),'primary':material('Primary target crimson',(.64,.018,.035),.43),'secondary':material('Secondary target red',(.35,.045,.05),.48),'shorts':material('Charcoal compression shorts',(.045,.051,.064),.75),'shoe':material('Graphite shoes',(.055,.061,.075),.7)}
 atlas(body,recipe,mats)
 m={'floor':material('Graphite rubber',(.035,.041,.055),.85),'steel':material('Powder coated frame',(.13,.15,.18),.4,.4),'pad':material('Black bench upholstery',(.065,.073,.086),.72),'chrome':material('Machined steel',(.48,.53,.59),.25,.85),'plate':material('Charcoal bumper',(.095,.11,.145),.52)}
 bar=equipment(ex,m);scene=studio(ex,preview);n=int(recipe['seconds']*scene.render.fps);scene.frame_start=1;scene.frame_end=n
 qc={'exercise_id':recipe['id'],'frames':n,'joint_reach_max_m':0,'grip_target_max_m':0,'posed_bone_length_max_m':0,'character_vertices':len(body.data.vertices),'character_faces':len(body.data.polygons),'third_party_content':False,'note':'Numerical kinematic checks, not anatomical validation or collision proof.'}
 for frame in range(1,n+2):
  t=(frame-1)/n
  if ex=='deadlift':t=(t+.5)%1
  j,b,errors,grips,feet=make_pose(ex,t)
  qc['joint_reach_max_m']=max(qc['joint_reach_max_m'],*errors)
  for name,(a,c,r) in j.items():qc['posed_bone_length_max_m']=max(qc['posed_bone_length_max_m'],abs((c-a).length-(REST[name][1]-REST[name][0]).length))
  pose_rig(rig,j,frame);bar.location=b;bar.keyframe_insert(data_path='location',frame=frame)
  # Wrist-to-bar target is fixed; validate actual rig wrist world location and pose link.
  for side,g in zip(('L','R'),grips):
   wr=j['hand.'+side][0];grip=wr+unit(j['hand.'+side][1]-wr)*.055;qc['grip_target_max_m']=max(qc['grip_target_max_m'],(grip-V(g)).length)
 # Explicit pose/velocity closure, render first n frames, extra endpoint is authored but omitted.
 qc['evaluated_grip_max_m']=0;qc['evaluated_ankle_drift_max_m']=0;qc['loop_root_error_m']=0
 first=None
 for frame in range(1,n+2):
  scene.frame_set(frame)
  t=(frame-1)/n
  if ex=='deadlift':t=(t+.5)%1
  j,b,errors,grips,feet=make_pose(ex,t)
  for side,g,foot in zip(('L','R'),grips,feet):
   h=rig.pose.bones['hand.'+side];marker=h.head+unit(h.tail-h.head)*.055
   qc['evaluated_grip_max_m']=max(qc['evaluated_grip_max_m'],(marker-V(g)).length)
   qc['evaluated_ankle_drift_max_m']=max(qc['evaluated_ankle_drift_max_m'],(rig.pose.bones['foot.'+side].head-V(foot)).length)
  if frame==1:first=bar.location.copy()
  if frame==n+1:qc['loop_root_error_m']=(bar.location-first).length
 scene.frame_set(1);qc['bone_count']=len(rig.data.bones);qc['fidelity_status']='original 3D sculpt prototype; human/coach visual validation pending'
 (out/'qa.json').write_text(json.dumps(qc,indent=2)+'\n')
 if preview or stills:
  for name,frame in [('top',1),('mid',n//4+1),('bottom',n//2+1)]:
   scene.frame_set(frame);scene.render.filepath=str(out/f'{name}.png');bpy.ops.render.render(write_still=True)
  return
 # Native reproducible scene (with baked rig and animated props). 
 scene.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'),compress=True)
 scene.render.filepath=str(out/'frames'/'f_');(out/'frames').mkdir(exist_ok=True)
 bpy.ops.render.render(animation=True)
if __name__=='__main__':main()
