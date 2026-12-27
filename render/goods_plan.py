"""変わった小物の TRY から、試し撮りの予定を作る。小物は、日付の条件に関係なく必ず出す"""
import sys,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import goods
S=json.load(open("render/scenes.json")); T=[]; days={}
ROOMS=[("2026-12-29",c,k,"") for c,k in(("c1_empty_day",240),("c1_empty_lit",410),("c2_empty_day",240),("c2_empty_lit",410),("c3_empty_day",240),("c4_empty_day",240),("c5_empty_day",240),("c5_empty_lit",410))]
for n in ["rooms"] if sys.argv[1]=="rooms" else open(sys.argv[1]).read().split():
    for t in ROOMS if n=="rooms" and sys.argv[1]=="rooms" else goods.read(f"goods/{n}.py").get("TRY",[])[:3]:
        d,sc,slot,sky=(list(t)+[""])[:4]
        if sc not in S: print("Error 無い場面:",sc); continue
        days.setdefault(d,{"month":int(d[5:7]),"newyear":False,"ripe":.55,"mess":0,"sky":sky,"story":"plain","show":["植物_1","家族写真"]+(["WEATHER_"+sky] if sky else []),"gone":[]}); T.append([d,f"{sc}~{int(slot)}"])
json.dump({"days":days,"shots":[list(x) for x in dict.fromkeys(map(tuple,T))][:9],"scenes":S},open(sys.argv[2],"w"))
