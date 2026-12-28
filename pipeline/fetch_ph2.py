import importlib.util,sys,json
from concurrent.futures import ThreadPoolExecutor
src=open(sys.argv[2]).read().split("with ThreadPoolExecutor")[0];ns={};exec(compile(src,'ph','exec'),ns)   # reuse the helpers of fetch_ph.py (own script)
O=sys.argv[1];ns['T'].clear();ns['T'].update(rubble='2k',brown_mud_03='2k',gravel_concrete_03='2k',worn_asphalt='2k')
with ThreadPoolExecutor(6) as e:
    ms=[e.submit(ns['model'],i) for i in('old_tyre','Barrel_01','barrel_03','wooden_crate_01','painted_wooden_bench','utility_box_01','weed_plant_02','concrete_road_barrier','cardboard_box_01','tree_stump_01','plastic_crate_01','wooden_ladder_02','street_lamp_01','bark_debris_01','namaqualand_stones_01')]
    info=dict(e.map(ns['tex'],list(ns['T'])))
    for m in ms:
        try:m.result()
        except Exception as x:print('fail',x)
p=O+'/sizes.json';d=json.load(open(p));d.update(info);json.dump(d,open(p,'w'));print(info)
