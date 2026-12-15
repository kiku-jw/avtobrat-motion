from cam import mat, v
from shop import Metal,np
# housing at the measured angle of the LH factory halo. The optics and the lens
# at the end of the shot use the same physical iris, at 47% scale.
mark=v(-1.8794,-.6212,.6916)
az,el,mag=13.419,4.922,.473
R=mat(az-90,0,-el)
deck=['stage/optic/projectcar.bin','stage/optic/carLED.bin']
def build():
 t=np.fromfile('library/coupe.bin','f').reshape((-1,3,8))
 p=t[:,:,:3].mean(1)
 q=(p-mark)@R
 m=t[:,0,3].astype(int)
 r=np.linalg.norm(q[:,[0,2]],axis=1)
 kill=(((m==11)|(m==12))&(p[:,1]<-.559))|((m==13)&(r<.051)&(abs(q[:,1])<.106))
 t[~kill].tofile(deck[0])
 drum=Metal()
 drum.lathe(1,(0,0,0),[(.041,.0393,65),(.006,.0393,64),(.003,.0394,63),(.0004,.0401,90),(-.0012,.0423,64),(-.0019,.0427,63),(-.0019,.0432,65),(-.0017,.044,91),(-.0024,.0447,91),(-.0026,.0463,91),(-.0019,.0471,65),(-.0012,.0474,64),(-.0012,.0489,63),(-.0008,.0495,63),(-.0008,.0502,90),(-.0024,.0515,62),(-.0024,.0521,91),(-.0033,.053,91),(-.0037,.055,91),(-.0035,.0575,91),(-.0026,.0584,64),(-.0016,.0588,63),(.0016,.0603,65),(.009,.0613,90),(.021,.061,64),(.023,.0585,65),(.031,.042),(.041,.0393)],63,512)
 # precision-bored metal ribs at the edge of each light guide
 for i in [.0448,.04649,.05282,.05742]:
  y=-.0026 if i<.05 else -.00392
  drum.lathe(1,(0,0,0),[(y+.00016,i-.00019),(y,i-.00002),(y+.00002,i+.00006),(y+.00019,i+.00016)],90,432)
 # centrally domed projector, behind the moving diaphragm
 drum.lathe(1,(0,0,0),[(.0161+13*r*r,r,92)for r in np.linspace(0.,.0216,29)]+[(.024,.023,63),(.031,.028,65),(.034,.041)],63,304)
 drum.save(deck[1])
if __name__=='__main__':build()
