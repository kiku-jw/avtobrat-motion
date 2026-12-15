from cam import *
dims=['assets/'+n+'.bin.ao' for n in ('winter','alloy','bolts','cap')]
def wheel(at=(0.,0.,.35),yaw=0,tilt=0,roll=0,split=0.,split2=0.,split3=0.,spinLug=0.,spinCap=0.,scale=1.):
 rot=mat(yaw,roll,tilt,scale);a=np.array(at)
 return [pose(0,a,rot),pose(1,a-rot[:,1]*split,rot),pose(2,a-rot[:,1]*(split+split2),rot@mat(0,spinLug,0)),pose(3,a-rot[:,1]*(split+split3),rot@mat(0,spinCap,0))]
def cold(ex=.965,sweep=0.,key=1.,edge=1.,ground=0.,bright=1.,scan=.0,strength=0,axis=(0,0,1)):
 return style(1,ex,sweep,1.,key,edge,ground,bright,[scan,strength,0.,0.,*axis])
if __name__=='__main__':
 q=Queue('tests/wheels-post.txt',int(os.getenv('W',512)),dims)
 for i,params in enumerate([((0,0,.35),90,0,.79,57),((0,0,.35),57,14,.84,61),((0,0,.35),27,21,.91,52),((0,0,.35),6,6,.73,57),((0.,-.124,.35),24,19,1.083,53,.5,.5,14),((0,.0,.35),76,14,.82,58,.5,.5,0),((-.3,-.03,.391),24,9,.311,56,.5,.5,-26,5.6,-.008),((0.,-.085,.593),77,6,.41,62,.5,.5,-20,5.6),((.0,-.11,.35),72,-2,.341,53,.5,.5,4,6.7,.031),((0.,0.,.316),62,8,.953,57,.5,.49),((0,0,.35),65,10,.77,61),((0.,0.,.35),105,11,.84,47,.5,.52,-11)]):
  state=lambda t:(cam(*params),cold(sweep=i*.16-.2,ground=1 if i==9 else 0),wheel(split=.323,split2=.16,split3=.229,roll=-17) if i==4 else wheel(at=(0,0,.316)) if i==9 else wheel(roll=21 if i==10 else 0,tilt=-15 if i==10 else 0))
  q.send(f'tests/t{i:02d}.png',state,samples=int(os.getenv('S',10)))
 q.close()
