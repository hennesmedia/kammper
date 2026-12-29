"""Turns the wind-test drag into power, fuel and range.  python savings.py
Only the shape changes between the two columns: same length, width, height and loaded weight, same tow vehicle, 65 mph on flat road, no wind.
drag area = whole rig (tow vehicle and trailer) from wind/results.json."""
import json
from pathlib import Path
H=Path(__file__).resolve().parents[1]; W=json.loads((H/"plans/weights.json").read_text()); T=json.loads((H/"wind/results.json").read_text()); V=65*.44704; GAS=3.34; KWH=.40; PACK=110; EV=6900; SUV=5700
air=lambda c,v=V:.5*1.2*c*v**3/745.7
hp=lambda c,lb,v=V:air(c,v)+.012*lb*4.448*v/745.7
O={}
for i,k,n in (("R","R","Fixed bed"),("U","T","Slide-out, U sofa"),("L","T","Slide-out, L sofa"),("S","T","Slide-out, long sofa")):
    lb=W[i]["loaded"]; r={}
    for s in ("ordinary","final"):
        c=T[f"t_{s}_{k}"]["drag_area_m2"]; p=hp(c,SUV+lb); mpg=65/(p/.85*.45/6.1); e=hp(c,EV+lb)*.7457/.88/65+.8/65
        r[s]=dict(drag_area=round(c,2),hp=round(p),air_hp=round(air(c)),mpg=round(mpg,1),gal_per_1000=round(1000/mpg),kwh_per_mile=round(e,2),range_miles=round(PACK/e))
    a,b=r["ordinary"],r["final"]; r["saves"]=dict(gal_per_1000=a["gal_per_1000"]-b["gal_per_1000"],fuel_pct=round(100*(1-b["gal_per_1000"]/a["gal_per_1000"])),range_pct=round(100*(b["range_miles"]/a["range_miles"]-1)),drag_pct=round(100*(1-b["drag_area"]/a["drag_area"])),dollars_per_1000=round((a["gal_per_1000"]-b["gal_per_1000"])*GAS)); O[i]=dict(name=n,loaded=lb,**r)
(H/"plans/savings.json").write_text(json.dumps(dict(models=O,assumes=dict(mph=65,gas_dollars=GAS,battery_kwh=PACK,tow_vehicle_lb=SUV,electric_vehicle_lb=EV,rolling=.012,engine_brake_lb_per_hp_hour=.45,driveline=.85,electric_driveline=.88)),indent=1)); print(json.dumps(O["U"],indent=0)); print({k:v["saves"] for k,v in O.items()})
