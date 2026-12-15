import json
from motion import *
from functools import lru_cache
from math import tanh
FONTS.update(soft='Montserrat-Medium.otf',semi='Montserrat-SemiBold.otf')
TITLES=json.loads((Path(__file__).resolve().parents[1]/'titles.json').read_text(encoding='utf-8'))
CLOUD='f3f9ff';PALE='fffcf7';COPPER='ffb076';FLINT='09192c';CYAN='a3e1ff'
KERN={'То':-86,'Тв':-62,'Та':-71,'Ти':-34,'Ук':-38,'Ав':-22,'ри':-4,'Р1':-19,'Пр':-7,'ор':0,'ро':-5,'ві':-8,'кр':-6,'ка':-24,'ім':-7,'ті':-11,'ік':-6,'ає':-11,'ЛА':-22,'ді':-5,'АВ':-13,'Ar':-24,'e.':-12,'о?':-29,'е?':-29,'а?':-21,'Кр':-9,'ну':-9,'і.':-13,'ьк':-12,'УШ':-24,'АЙ':-13,'НА':-9,'ЗА':-13,'0 ':0,'МО':-11,'во':-9,'і?':-14,'ту':-20,'ці':-13,'су':-6,'ТІ':-12,'ет':-11,'СУ':-34,'ГО':-28,'ТИ':-7,'Як':-17,'5×':17,'×1':20,'у.':-31,'у?':-37,'с.':-26}
@lru_cache(4096)
def lines(font_id,txt,space):
 path=sk.Path();g=[];x=0.;previous=''
 for ch in txt:
  p,w=glyph(font_id,ch)
  x+=KERN.get(previous+ch,0)
  if p is not None:
   path.addPath(p,x,0.);g.append((p,x,w,ch))
  x+=w+space;previous=ch
 return g,path,path.computeTightBounds()
def clamp01(z):return min(max(z,.0),1.)
def focus(c,x,y,rx,ry,a,col='000713'):
 if a>.004:glow(c,x,y,rx,ry,col,a,blend=None)
def shade(c,a=1.,bottom=True,mid=.78,size=.43,col='030711'):
 if a<.001:return
 y0=H*(mid-(-1 if not bottom else 1)*size*.52)
 y1=H*(mid+(-1 if not bottom else 1)*size*.52)
 fill(c,'ffffff',a=a,shader=linear(0,y0,0,y1,[(col,0.),(col,.27),(col,.781),col],[0.,.45,.789,1.]))
def alpha(b,start,end,lead,trail):
 return smooth((b-start)/lead)*(1.-smooth((b-end+trail)/trail))
def fine(c,txt,x,y,h,b,start,end,ft='semi',color=PALE,tracking=-16,enter=.621,leave=.341,mode='focus',strength=1.,shadeAlpha=.0,width=None,moving=0.,bevel=0.,accent=None,doGlow=.0,scaleOut=1.,align=.5,slant=0.):
 if b<=start+.0001 or b>=end-.0001:return
 pre=clamp01((b-start)/enter);post=clamp01((b-end+leave)/leave)
 amp1=opacity=smooth(pre/.59)*(1.-smooth(post))
 if opacity<.004:return
 hold=(b-start)/(end-start)
 nt=int(round(tracking))
 chars,path,box=lines(ft,txt,nt)
 M=len(chars)
 y=y+moving*(1.-2.*hold)
 sc=(1.-scaleOut)*(1.-hold)+scaleOut
 a=opacity*strength
 if mode=='focus' or mode=='soft':
  sc*=1.+.047*pow(1.-pre,2.)-.015*post
 elif mode=='expand':sc*=1.-.088*pow(1.-pre,2.)
 if width and width>0 and box.width()/box.height()*h>width:h*=width/(box.width()/box.height()*h)
 scaleX=h*sc/box.height()
 scaleY=(h*sc)/box.height()
 w1=box.width()*scaleX
 left=(x-align*w1)-box.left()*scaleX
 top=y-box.centerY()*scaleY
 blurred=(1.-smooth(pre/.884))*h*(.053 if mode=='soft' else .084)+smooth(post)*.058*h
 if shadeAlpha:focus(c,x,y,max((w1+151.)*.72,230.),max(h*2.81,166.),a*shadeAlpha)
 c.save()
 if mode in ('roll','roll2','reel'):
  c.clipRect(R(x-w1*.6-15.,y-h*.63,w1*1.2+30,h*1.26),doAntiAlias=True)
 if slant:
  c.translate(x,y);c.skew(-slant,.0);c.translate(-x,-y)
 c.translate(left,top);c.scale(scaleX,scaleY)
 if doGlow>.0:c.drawPath(path,paint(color,a*doGlow,blur=.101*h/scaleY))
 if pre>=.999 and post<.001 and not accent and mode!='hard':
  c.drawPath(path,paint(color,a))
 else:
  for j,(p,dx,w,ch) in enumerate(chars):
   f=j/max(1,M-1)
   lag=.44*f
   if mode=='expand':lag=.383*abs(2*f-1.)
   if mode=='roll2':lag=.34*(1.-f)
   t=clamp01((pre-lag)/(1.-lag))
   e=1.-out(t,3.)
   u=smooth(post)
   alphaL=a*smooth(t/.51)
   if alphaL<.003:continue
   szY=1.;szX=1.;twist=0.;dt=0.;rise=0.
   if mode=='expand':
    dt=(f-.5)*e*h*1.12;szY=1.-.089*e;szX=1.-.573*e;rise=e*.063*h
   elif mode in ('roll','roll2','reel'):
    mul=1. if mode=='roll' else -1. if mode=='roll2' else (1. if j%2==0 else -1.)
    rise=h*(1.13*e*mul-u*.722*mul);szY=1.-.27*e-.074*u
    dt=.31*h*(.5-f)*e
   elif mode=='cut':
    dt=-.251*e*h;szX=1.-.771*e;rise=.24*h*e;twist=-7.*e
   else:
    rise=h*(.18*e-.094*u)
    dt=1.611*h*(f-.5)*e
   col=accent[1] if accent and j>=M-accent[0] else color
   c.save();c.translate(dx+w/2.+dt/scaleX,box.centerY()+rise/scaleY)
   c.rotate(twist);c.scale(szX,szY);c.translate(-w/2.,-box.centerY())
   pnt=paint(col,alphaL,blur=blurred/scaleY if blurred>.41 else 0)
   c.drawPath(p,pnt);c.restore()
 c.restore()
# 'fine' draws actual outlines. Positions use the full camera gate (1080 by 1350).
INK='091e33'
GLACIER='98ddff'
APRICOT='ffb77c'
CHALK='fffbf5'
def lineHeight(c,content,ft,track,h):
 return h*lines(ft,content,track)[2].width()/lines(ft,content,track)[2].height()
def headline(c,txt,b,start,end,y,h,wd,kind='A',ft='semi',space=-31,**opts):
 base=dict(ft=ft,tracking=space,color=CHALK if kind=='A' else CLOUD,mode='focus',enter=.613,leave=.347,width=wd,scaleOut=.993)
 base.update(opts)
 fine(c,txt,540,y,h,b,start,end,**base)
def closer(c,b,a,e,k):
 snow=k=='B'
 color=GLACIER if snow else APRICOT
 g=alpha(b,a,e,.47,.31)
 y=936 if snow else 578
 if snow:shade(c,g*.52,True,.848,.452,'021122')
 else:focus(c,540,690,535,521,g*.422,'030405')
 # The service and the invitation read even in a muted preview.
 headline(c,TITLES['CTA']['service'],b,a,e,y,82,824 if snow else 704,k,'mb',-43,enter=.571,leave=.327,mode='expand',scaleOut=1.)
 headline(c,TITLES['CTA']['commission'],b,a+.18,e,y+(94 if snow else 93),58,668 if snow else 562,k,'soft',-31,enter=.564,leave=.319,mode='focus',scaleOut=1.)
 headline(c,TITLES['CTA']['contact'],b,a+.432,e,y+(223 if snow else 202),51,595,k,'semi',-14,color=color,enter=.547,leave=.312,mode='roll',scaleOut=1.)
def cardA(c,f):
 b=f/14.0625
 if b<3.815:
  b-=.267*(1.-smooth((b-.177)/.623))
  g=alpha(b,-.027,3.786,.446,.373)
  shade(c,g*.612,False,.171,.394,'08090c')
  headline(c,TITLES['A']['question'],b,-.084,3.779,308,92,877,'A','mb',-42,enter=.592,leave=.279,mode='roll',moving=-10,shadeAlpha=.32,accent=(1,APRICOT))
 elif b<5.56:
  headline(c,TITLES['A']['answer'],b,3.837,5.532,676,134,413,'A','mb',-33,enter=.279,leave=.249,shadeAlpha=.537,accent=(1,APRICOT),scaleOut=1.039)
 elif b<13.92:
  g=alpha(b,6.18,11.982,.49,.384)
  shade(c,g*.91,False,.188,.468,'060b10')
  headline(c,TITLES['A']['turn'],b,6.14,11.955,190,58,805,'A','semi',-32,mode='focus',enter=.704,leave=.357,shadeAlpha=.217)
  headline(c,TITLES['A']['camera'],b,6.479,11.991,309,112,693,'A','mb',-38,color=APRICOT,mode='roll2',enter=.619,leave=.367,shadeAlpha=.401)
 elif b<26.:
  # The model number is a real object in the room. Leave its faces unobstructed.
  g=alpha(b,21.32,25.838,.399,.333)
  if g>0:
   shade(c,.41*g,False,.097,.306,'030711')
   headline(c,TITLES['A']['model'],b,21.297,25.829,208,85,802,'A','mb',85,enter=.747,leave=.363,mode='expand',shadeAlpha=.163,scaleOut=.991)
   headline(c,TITLES['A']['edition'],b,21.56,25.817,313,39,809,'A','semi',76,color=APRICOT,enter=.619,leave=.321,mode='soft')
 elif b<34.:
  g=alpha(b,30.508,33.994,.519,.319)
  if g>.0:
   shade(c,g*.654,True,.835,.435,'04070B')
   headline(c,TITLES['A']['power'],b,30.514,33.996,1098,102,705,'A','mb',-45,enter=.635,leave=.324,mode='roll',shadeAlpha=.28,accent=(4,APRICOT))
   headline(c,TITLES['A']['drive'],b,30.811,33.994,1210,45,684,'A','soft',9,enter=.519,leave=.361)
 elif b>=37.99 and b<42.:
  g=alpha(b,38.02,41.998,.424,.259)
  shade(c,g*.834,False,.111,.328,'0c0807')
  headline(c,TITLES['A']['gear'],b,38.023,41.984,124,56,811,'A','semi',-18,enter=.616,leave=.339,shadeAlpha=.672,accent=None)
 elif 42.<=b<46.:
  headline(c,TITLES['A']['price_question'],b,42.059,45.941,322,113,800,'A','semi',-43,enter=.518,leave=.303,mode='roll',moving=-8,shadeAlpha=.29,accent=(1,APRICOT),scaleOut=1.027)
 elif 46.<=b<54.:
  g=alpha(b,46.,53.979,.414,.381)
  shade(c,.513*g,True,.831,.321,'08090C')
  shade(c,.466*g,False,.079,.274,'160e0e')
  headline(c,TITLES['A']['example'],b,45.974,53.904,124,31,832,'A','semi',133,enter=.698,leave=.337,mode='soft',shadeAlpha=.212)
  headline(c,TITLES['A']['price'],b,45.996,53.918,1058,116,813,'A','mb',-41,enter=.832,leave=.421,mode='roll',shadeAlpha=.163,accent=(1,APRICOT),scaleOut=.988)
  headline(c,TITLES['A']['bargain'],b,46.391,53.912,1185,44,600,'A','soft',2,enter=.581,leave=.346,mode='soft')
 elif b>=57.58:closer(c,b,58.23,65.,'A')
def cardB(c,f):
 b=f*70./900.
 if b<4.:
  g=alpha(b,-.08,3.919,.37,.32)
  shade(c,.874*g,True,.815,.516,'041427')
  headline(c,TITLES['B']['question'],b,-.081,3.904,1153,89,873,'B','mb',-36,enter=.558,leave=.323,mode='expand',shadeAlpha=.35,accent=(1,GLACIER))
 elif b<7.977:
  headline(c,TITLES['B']['size'],b,3.997,7.337,167,91,745,'B','semi',-33,enter=.522,leave=.371,mode='roll2',shadeAlpha=.376,accent=(1,GLACIER))
 elif b<11.346:
  headline(c,TITLES['B']['answer'],b,7.961,9.529,1168,110,456,'B','mb',-19,enter=.242,leave=.29,mode='expand',scaleOut=.97,shadeAlpha=.51)
 elif b<21.14:
  g=alpha(b,15.562,20.707,.423,.368)
  if g>0.:
   shade(c,.58*g,True,.818,.408,'051124')
   headline(c,TITLES['B']['rims'],b,15.576,20.716,1178,62,875,'B','semi',-19,enter=.731,leave=.35,mode='expand',shadeAlpha=.23)
 elif b<26.:
  g=alpha(b,21.203,23.939,.367,.336)
  if g>.0:
   shade(c,.797*g,True,.856,.375,'031125')
   headline(c,TITLES['B']['bolt_circle'],b,21.224,23.948,1151,90,641,'B','mb',13,mode='roll',enter=.531,leave=.331,shadeAlpha=.496)
 elif 40.02<=b<44.:
  headline(c,TITLES['B']['price'],b,40.012,43.977,204,111,801,'B','mb',-38,color=INK,enter=.628,leave=.312,mode='roll',scaleOut=.987)
 elif 44.<=b<46.91:
  headline(c,TITLES['B']['one'],b,44.239,46.847,202,84,823,'B','semi',-34,enter=.433,leave=.286,mode='focus',shadeAlpha=.414)
 elif 53.91<=b<57.83:
  headline(c,TITLES['B']['all'],b,53.981,57.817,239,89,881,'B','mb',-39,color=INK,enter=.559,leave=.348,mode='expand',scaleOut=.976)
 elif 57.83<=b<63.:
  g=alpha(b,57.83,62.986,.514,.357)
  fill(c,'ffffff',a=g*.883,shader=linear(0,892,0,1349,[('edf6ff',0.),('ddf0fb',.64),'cce7f0'],[0.,.49,1.]))
  headline(c,TITLES['B']['example'],b,57.862,62.948,134,30,840,'B','semi',129,color=INK,enter=.427,leave=.347,mode='soft',strength=.859)
  headline(c,TITLES['B']['price'],b,57.887,62.957,1053,101,779,'B','mb',-37,color=INK,enter=.675,leave=.344,mode='roll')
  headline(c,TITLES['B']['specs'],b,58.096,62.927,1189,49,893,'B','semi',11,color=INK,enter=.664,leave=.316,mode='expand')
 elif b>=63.:closer(c,b,64.313,69.178,'B')
def shot(c,img,f,kind):
 graphic(c,img)
 (cardA if kind=='A' else cardB)(c,f)
