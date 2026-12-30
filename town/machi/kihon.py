# 梨野でない街の設計の、共通の部分（keikaku/sekkei.py から読まれる）。先に _tonari（もう出来ているとなりの街）、WAKU、MASU_HANI を決めておく
import runpy as _r,sys as _s
_K=_r.run_path(os.path.join(os.path.dirname(MOTO),"..","watase.py")); import tonari as _t
TONARI=_t.yomu(_tonari,WAKU) if _tonari else None; a_,b_,c_,d_=MASU_HANI; UKE=globals().get("_uke",(0,0,0,0)); _u=lambda v:-(-v//250); MASU=[(x,y) for x in range(a_-_u(UKE[2]),c_+_u(UKE[0])+1) for y in range(b_-_u(UKE[3]),d_+_u(UKE[1])+1)]
def _naka(e,n,m=0): return WAKU[0]+m<=e<=WAKU[2]-m and WAKU[1]+m<=n<=WAKU[3]-m
# 無い物は、ずっと遠くに置く
_F=9e4; RAIL=[(_F,_F),(_F+300,_F),(_F+600,_F)]; RAIL_Z=[(_F,5),(_F+600,5)]; STATION=(_F+300,_F-20); TUNNEL=(_F+5e3,_F+5.1e3); RIVER=[(_F,_F+900),(_F+500,_F+900)]; BROOK=[(_F,_F+1500),(_F+500,_F+1500)]; CHIKADO=None
KAIDAN=[]; TAKASA={}; KOUKA=[]; IKE={}; MUKI={}; MISE=[]; ASOBI=[]; SOUDEN=[]; BASU=[]; KOFUN=[]; EKIMAE=[(_F,_F),(_F+1,_F),(_F,_F+1)]
SITES=[k for k in _K["SHISETSU"] if _naka(k[2],k[3],20)]; KOMONO=[k for k in _K["KOMA"] if _naka(k[2],k[3],20)]; MACHI=_K["CHO"]
def JIMEN(C): H=_K["jimen"](C); return _t.najimu(C,H,TONARI) if TONARI else H
def _hiku():
    """道の線は、どの区切りでも同じ物を、受け持つ所だけに切って使う"""
    import numpy as np; from scipy.interpolate import CubicSpline
    def line(r):
        P=np.array(r[3],float)
        if "まっすぐ" in r[4] or len(P)<3: return np.vstack([np.linspace(a,b,max(2,int(np.hypot(*(b-a))/7)+1))[:-1] for a,b in zip(P,P[1:])]+[P[-1:]])
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T)**.7)]; c=CubicSpline(d,P,bc_type="natural"); return c(np.linspace(0,d[-1],int(np.hypot(*np.diff(P,axis=0).T).sum()/7)))
    return _t.ukeru(TONARI,_K["MICHI"],WAKU,line,uke=hako(150).bounds)
ROADS=_hiku()
