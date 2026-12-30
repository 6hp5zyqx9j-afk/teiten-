"""車の流れの決まり。一方通行の道の向き（nagare.json。決め方は keikaku/nagare.py）と、その標識。
   入口に青い矢印の板、出口の側に赤い丸の進入禁止、路面に白い矢印。自転車と人は、どちらへも通れる"""
import os,json,math,functools
import city,omote,share
from michi import drum
K={"自":(((.52,.99),(.42,.84)),((.2,.84),(.2,.02)),((.2,.84),(.8,.84),(.8,.02)),((.2,.57),(.8,.57)),((.2,.31),(.8,.31)),((.2,.04),(.8,.04))),
   "車":(((.1,.88),(.9,.88)),((.5,.99),(.5,.0)),((.2,.72),(.8,.72),(.8,.34),(.2,.34),(.2,.72)),((.2,.53),(.8,.53)),((.03,.18),(.97,.18))),
   "転":(((.02,.86),(.46,.86)),((.24,.98),(.24,.0)),((.07,.72),(.41,.72),(.41,.38),(.07,.38),(.07,.72)),((.07,.55),(.41,.55)),((.0,.2),(.48,.2)),((.6,.84),(.92,.84)),((.53,.56),(.99,.56)),((.74,.54),(.58,.12),(.9,.17)),((.8,.36),(.98,.03))),
   "を":(((.12,.8),(.86,.8)),((.44,.98),(.18,.44),(.42,.54),(.56,.46),(.58,.24)),((.92,.58),(.52,.36),(.32,.2),(.38,.05),(.84,.04))),
   "除":(((.08,.95),(.08,.0)),((.08,.93),(.34,.93),(.22,.68),(.36,.46),(.26,.32),(.12,.34)),((.68,.98),(.42,.62)),((.68,.98),(.99,.62)),((.54,.62),(.86,.62)),((.44,.42),(.97,.42)),((.7,.62),(.7,.03),(.6,.06)),((.56,.3),(.46,.1)),((.82,.3),(.94,.1))),
   "く":(((.72,.96),(.26,.52),(.76,.03)),)}
omote.K.update({k:v for k,v in K.items() if k not in omote.K})
@functools.lru_cache(None)
def _hyou(): return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"nagare.json")))
def muki(way):
    """0 両方向、1 道の点の並びの向きだけ、-1 その逆だけ"""
    return _hyou().get(getattr(way,"id",None),0) if way.kind=="道" else 0
def iriguchi(way,i):
    """端 i から入るだけの道か（この端へは、車が出てこない）"""
    m=muki(way); return m!=0 and (m>0)==(i==0)
def deguchi(way,i): m=muki(way); return m!=0 and (m>0)==(i==1)
class Ita:
    """棒に付いた板の面。n は向き（+1 で +y、-1 で -y）。x は棒の座標のまま渡す（字だけは text で）"""
    def __init__(s,P,n,y): s.P,s.n,s.y=P,n,y
    def men(s,m,A,k): s.P.poly(m,[(x,s.n*(s.y+k*.0012),z) for x,z in (A if s.n<0 else A[::-1])])
    def poly(s,m,A): s.P.poly(m,[(s.n*x,s.n*(s.y+y),z) for x,y,z in A])
def _kado(w,h,z,r=.03): return [(sx*(w-r)+r*math.cos(t),z+sz*(h-r)+r*math.sin(t)) for sx,sz,a in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for t in(math.radians(a),math.radians(a+45),math.radians(a+90))]
def _hojo(I,z):
    """「自転車を除く」の小さい板"""
    I.men("看板_白",_kado(.2,.05,z,.012),0); h=.054; s="自転車を除く"; omote.text(I,"鉄",s,omote.width(s,h)/2,z+h/2,h,.0016,bold=.13)
def _ippou(P):
    """一方通行。+x の向きへ進む。両面"""
    drum(P,"看板_白",0,0,.03,.03,0,2.86,8); z=2.62
    for n in(1,-1): I=Ita(P,n,.036); I.men("看板_白",_kado(.3,.175,z),0); I.men("看板_青",_kado(.288,.163,z,.025),1); I.men("看板_白",[(-.235,z-.042),(.07,z-.042),(.07,z+.042),(-.235,z+.042)],2); I.men("看板_白",[(.06,z-.115),(.235,z),(.06,z+.115)],2); _hojo(I,z-.245)
    for u in(z-.1,z+.1,z-.245): P.box("鉄_灰",-.05,.05,-.034,.034,u-.012,u+.012,bottom=True)
def _kinshi(P):
    """進入禁止。+x へ進もうとする車に見せる（面は -x を向く）"""
    drum(P,"看板_白",0,0,.03,.03,0,2.88,8); z=2.55
    class F:
        poly=staticmethod(lambda m,A:P.poly(m,[(-.036-y,x,z) for x,y,z in A]))
    def men(m,A,k,o=1): P.poly(m,[(-.036-k*.0012,y,zz) for y,zz in A][::o])
    O=[(math.cos(math.tau*i/28),math.sin(math.tau*i/28)) for i in range(28)]
    men("看板_白",[(.3*a,z+.3*b) for a,b in O],0,-1); men("看板_赤",[(.291*a,z+.291*b) for a,b in O],1,-1); men("看板_白",[(-.225,z-.05),(.225,z-.05),(.225,z+.05),(-.225,z+.05)],2,-1); P.poly("変圧器",[(-.032,.3*a,z+.3*b) for a,b in O]); [P.box("鉄_灰",-.032,-.02,-.2,.2,u-.018,u+.018,bottom=True) for u in(z-.13,z+.13)]
    men("看板_白",_kado(.2,.05,z-.38,.012),0,-1); P.poly("変圧器",[(-.032,a,b) for a,b in _kado(.2,.05,z-.38,.012)]); h=.054; s="自転車を除く"; omote.text(F,"鉄",s,omote.width(s,h)/2,z-.38+h/2,h,.0016,bold=.13)
def ya(M,way,q,d,l=3.4):
    """路面の、まっすぐの矢印。q は根もとの道のり、d は進む向き"""
    def f(A):
        A=[(q+d*x,d*y) for x,y in A]; M.quad("線",[(*way.at(*p),way.top(*p)+.0125) for p in A])
    n=4; [f([(l*.62*i/n,-.075),(l*.62*(i+1)/n,-.075),(l*.62*(i+1)/n,.075),(l*.62*i/n,.075)]) for i in range(n)]; f([(l*.6,-.3),(l,0),(l*.6,.3)])
def tateru(M,way,i,n):
    """端 i の標識。n は交差点の、ほかの道の数"""
    import michi
    if n<1 or not muki(way) or way.L<9: return
    t=1 if i else -1; e=way.w/2-way.walk-.1 if way.walk else way.w/2-.1; q=way.L-.7 if i else .7
    if iriguchi(way,i): share.put(michi.Way(M,way,q,-t*e,-t),"標識｜一方通行",_ippou,0,0); way.L>16 and ya(M,way,q-t*4.5,-t)
    else: [share.put(michi.Way(M,way,q,s*e,-t),"標識｜進入禁止",_kinshi,0,0) for s in((-t,t) if way.w>=5.5 and n>2 else (-t,))]
