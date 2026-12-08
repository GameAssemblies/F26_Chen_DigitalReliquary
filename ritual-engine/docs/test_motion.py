import sys, json, math, random
from pathlib import Path
P=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(P/'mediapipe_app'))
from app import RitualMotionFeatures
from feature_extractor import Point
cfg=json.loads((P/'mediapipe_app/config.json').read_text())
def test(kind):
 e=RitualMotionFeatures(cfg);rng=random.Random(748);out=[];beats=138/60
 for frame in range(900):
  t=frame/30.;p=[Point(.5,.5,visibility=1) for _ in range(33)]
  if kind=='beat':dy=.008*math.sin(2*math.pi*beats*t);head=.015*math.sin(2*math.pi*beats*t)
  else:dy=rng.uniform(-.025,.025);head=rng.uniform(-.04,.04)
  p[11]=Point(.4,.38+dy);p[12]=Point(.6,.38+dy);p[23]=Point(.43,.62+dy);p[24]=Point(.57,.62+dy)
  p[0]=Point(.5,.25+dy+head)
  p[15]=Point(.2,.25);p[16]=Point(.8,.40)
  for i in [25,26,27,28]:p[i]=Point(.45+(i%2)*.10,.75+(i-25)*.04+(.018*math.sin(2*math.pi*beats*t) if kind=='beat' else rng.uniform(-.04,.04)))
  v=e.update([p],t)
  if t>10:out.append(v)
 return dict(head_lock_mean=sum(v['head_beat_lock'] for v in out)/len(out),head_lock_max=max(v['head_beat_lock'] for v in out),torso_rhythm_mean=sum(v['torso_rhythm'] for v in out)/len(out),head_energy_mean=sum(v['head_nod_energy'] for v in out)/len(out))
r={k:test(k) for k in ['beat','flailing']}
assert r['beat']['head_lock_mean']>.8
assert r['flailing']['head_lock_max']<.72
(P/'docs/ritual_motion_verification.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
