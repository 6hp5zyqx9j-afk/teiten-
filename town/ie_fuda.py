"""家でやる教室や治療院。ふつうの家の、道ぞいのすみに札が立つ。そろばん、習字、ピアノ、英語、接骨院、はりきゅう、通いの介護の家
   どの家かは、使い道と年と種から決まる（地図が同じなら、いつも同じ）"""
import math,random
import kit,omote
from michi import bar,drum
# 札の字、小さい字、地、字の色、街にいくつ、家どうしの近さの下限(m)
SHU=(("ソロバン","キョウシツ","看板_白","看板_赤",9,260),("シュウジ","ショドウ","木","看板_白",8,260),("ピアノ","レッスン","看板_白","布_青",12,220),("セッコツイン","","看板_緑","看板_白",8,300),("ハリキュウ","","看板_白","看板_緑",6,350),("デイサービス","ナシノ","布_桃","看板_白",6,420),("エイゴ","カイワ","看板_黄","看板_青",7,280))
if "ピ" not in omote.K: omote.K["ピ"]=omote.K["ヒ"]+(tuple((.92+.09*math.cos(math.tau*i/10),.96+.09*math.sin(math.tau*i/10)) for i in range(11)),)
_E={}
def erabi():
    if not _E:
        import city,saka; _E[None]=0
        S=[l for l in city.chizu()["敷地"] if l["use"]=="家" and l.get("r") and not l.get("name") and l.get("st") in(None,"") and l["r"][3]>8.5 and l["r"][4]>9 and (l.get("y") or 0)>1955]; U=set()
        for i,(t,_,_,_,n,g) in enumerate(SHU):
            C=sorted(S,key=lambda l:random.Random(f"{t}{l['s']}").random()/(1+3*(math.hypot(l["r"][0]-450,l["r"][1]+60)<700))); A=[]
            for l in C:
                x,y=l["r"][:2]
                if l["s"] in U or any(math.hypot(x-a,y-b)<g for a,b in A): continue
                f=saka.foot(l)
                if f and abs(f["h"])>.12 or l["r"][3]*l["r"][4]<(150 if t=="デイサービス" else 80): continue
                A.append((x,y)); U.add(l["s"]); _E[l["s"]]=i
                if len(A)>=n: break
    return _E
def oku(M,l,L):
    if l["use"]!="家" or L<2: return
    i=erabi().get(l["s"])
    if i is None: return
    x,y,a,w,d=l["r"]; t,s,bg,ink,_,_=SHU[i]; P=kit.Put(M,x,y,a,l["z"]); u=(w/2-.55)*(1 if random.Random("札"+l["s"]).random()<.5 else -1); v=d/2-.32
    if t in("セッコツイン","デイサービス"):                                    # 光る縦の看板
        P.box("鉄_灰",u-.05,u+.05,v-.05,v+.05,0,3.2); P.box("看板灯_白" if bg=="看板_白" else bg,u-.3,u+.3,v-.06,v+.06,1.55,3.25,bottom=True); h=min(.36,1.6/(len(t)*1.13))
        for o in(0,math.pi): omote.text(kit.Put(M,*P.p(u,v,0)[:2],a+o,l["z"]),ink,t,h*.43,3.2,h,.063,down=True,bold=.13)
    else:                                                                    # 塀の上から見える高さの札
        [bar(P,"鉄_灰",(u+o*.32,v,0),(u+o*.32,v,2.45),.02,5) for o in(-1,1)]; P.box(bg,u-.36,u+.36,v-.02,v+.02,1.45,2.45,bottom=True); h=min(.2,.62/(len(t)*.94))
        for o in(0,math.pi): Q=kit.Put(M,*P.p(u,v,0)[:2],a+o,l["z"]); omote.text(Q,ink,t,omote.width(t,h)/2,2.34,h,.023,bold=.14); s and omote.text(Q,ink,s,omote.width(s,.1)/2,2.02,.1,.023,bold=.12); [Q.front(ink,-.26,.26-.12*(j%2),1.6+.09*j,1.615+.09*j,.022) for j in range(4)]

