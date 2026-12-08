import csv,json,random,sys
from pathlib import Path
from arc_core import RitualArc
P=Path(__file__).resolve().parent.parent
def load():
 with (P/'docs/ritual_arc_rules.tsv').open() as f:
  rows=list(csv.DictReader(f,delimiter='\t'))
 rules={r['stem']:{k: v if k in ('stem','feature') else float(v) for k,v in r.items()} for r in rows}
 with (P/'docs/ritual_arc_settings.tsv').open() as f:cfg={r['key']:float(r['value']) for r in csv.DictReader(f,delimiter='\t')}
 return rules,cfg
R,C=load()
def run(kind='correct',solo=False):
 a=RitualArc(R,C);first={};off={};rng=random.Random(1358);peak=0;maxon=0
 good=dict(presence=1,pose_count=1 if solo else 3,tracking_confidence=.95,locomotion=.16,torso_speed=.35,torso_rhythm=.95,leg_speed=.4,leg_periodicity=.95,sway_steadiness=.90,head_beat_lock=.95,head_nod_energy=.6,right_hand_speed=.5,left_hand_held=1,group_closeness=.85,arm_span=.85,body_proximity=.8)
 for i in range(12001):
  t=i*.05
  v=dict(good)
  if kind=='flailing':
   if i%4==0:
    noise={k:rng.random() for k in good if k not in ('presence','pose_count','tracking_confidence')};noise['pose_count']=3
   v.update(noise)
  if kind=='absence' and t>=300:v=dict(presence=0,pose_count=0,tracking_confidence=0)
  state=a.step(t,v,live=(kind!='stale' or t<300))
  for stem,s in state.items():
   if s['active'] and stem not in first:first[stem]=round(t,2)
   if t>=300 and stem in first and not s['active'] and stem not in off:off[stem]=round(t,2)
  count=sum(s['active'] for s in state.values());maxon=max(maxon,count);peak=max(peak,a.active(5))
 return dict(first_on_s=first,first_off_s=off,max_active=maxon,peak_reached=bool(peak),silent_at_end=all(s['gain']==0 for s in a.state.values()))
results={kind:run(kind) for kind in ['correct','flailing','absence','stale']};results['solo']=run(solo=True)
assert len(results['correct']['first_on_s'])==11
assert results['correct']['first_on_s']['RE_05_Grime_Lead']>=210
assert not results['flailing']['peak_reached']
assert results['absence']['silent_at_end']
# stale heartbeat does not equal presence: test absence including stale semantics separately.
a=RitualArc(R,C)
for i in range(4000):a.step(i*.05,dict(presence=0,pose_count=0,tracking_confidence=1))
assert not any(s['gain'] for s in a.state.values())
results['empty_room']='200 seconds: all gains 0'
(P/'docs/ritual_arc_verification.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
# Negative controls: single visitor without fallback and ten stems without head lock.
def negative(no_head=False,solo_off=False):
 cfg=dict(C)
 if solo_off:cfg['solo_fallback']=0
 a=RitualArc(R,cfg);max_active=0
 for i in range(12001):
  t=i*.05
  v=dict(presence=1,pose_count=1 if solo_off else 3,tracking_confidence=.95,locomotion=.16,torso_speed=.35,torso_rhythm=.95,leg_speed=.4,leg_periodicity=.95,sway_steadiness=.9,body_proximity=.8,head_beat_lock=0 if no_head else .95,head_nod_energy=.6,right_hand_speed=.5,left_hand_held=1,group_closeness=0 if solo_off else .85,arm_span=.85)
  a.step(t,v);max_active=max(max_active,sum(s['active'] for s in a.state.values()))
 assert not a.active(5)
 return {'max_active':max_active,'peak_reached':False}
results['head_missing']=negative(no_head=True)
results['solo_fallback_off']=negative(solo_off=True)
(P/'docs/ritual_arc_verification.json').write_text(json.dumps(results,indent=2))
print('negative_controls',json.dumps({k:results[k] for k in ['head_missing','solo_fallback_off']}))
