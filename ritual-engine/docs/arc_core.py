"""Pure, deterministic ritual state machine. No TD, I/O, audio or wall clock.
step(now, feature_dict, live=True, beatpos=None) is the simulation/production hook.
"""
import math
class RitualArc:
    def __init__(self,rules,settings):
        self.rules=rules; self.cfg=settings; self.reset()
    def reset(self):
        self.last=None;self.enter=None;self.absent=None;self.last_choir=-1e9
        self.engagement=0.;self.engaged_s=0.; self.stage=0
        self.state={k:dict(active=0,gain=0.,progress=0.,hold=0.,bad=0.,solo=0.,on=None,pending=None,qidx=None) for k in self.rules}
    def by(self,n): return next(k for k in self.rules if k.startswith('RE_%02d_'%n))
    def active(self,n):return self.state[self.by(n)]['active']
    def age(self,n,now):
        s=self.state[self.by(n)];return now-s['on'] if s['active'] and s['on'] is not None else 0.
    def step(self,now,v,live=True,beatpos=None):
        c=self.cfg;dt=max(0.,min(.1,now-self.last)) if self.last is not None else 0.;self.last=now
        beat=60/c['bpm']; bp=now/beat if beatpos is None else beatpos
        present=live and v.get('presence',0)>=.5 and v.get('pose_count',0)>=1
        if present:
            if self.enter is None:self.enter=now
            self.absent=None
        else:
            if self.absent is None:self.absent=now
        absent_age=now-self.absent if self.absent is not None else 0.
        lost=(not live) or absent_age>=c['absence_grace_s']
        session=max(0.,now-self.enter) if self.enter is not None else 0.
        conf=v.get('tracking_confidence',0)>=c['confidence_min']
        choir_count=sum(self.active(n) for n in (7,8,9))
        # Engagement is measured rhythmic participation, not raw motion energy.
        target=(.45*v.get('torso_rhythm',0)+.30*v.get('head_beat_lock',0)+.25*v.get('leg_periodicity',0)) if present and conf else 0.
        self.engagement+=(target-self.engagement)*(1-math.exp(-dt/max(c['engagement_tau_s'],.001)))
        if self.active(1) and self.engagement>=c['engagement_threshold']:self.engaged_s+=dt
        else:self.engaged_s=0.
        # Evaluate in arc order; pending choir onsets are staggered at the commit, not request.
        for stem,r in self.rules.items():
            s=self.state[stem];n=int(stem[3:5]);metric=v.get(r['feature'],0.)
            eligible=present and (conf or n==11)
            if n!=11:eligible=eligible and self.active(11) and self.age(11,now)>=c['arrival_dwell_s']
            if n in (7,8,9):eligible=eligible and self.active(10) and self.age(10,now)>=c['texture_choir_dwell_s']
            if n in (1,2,6,3,4,5):eligible=eligible and choir_count>=c['choirs_for_pulse']
            if n in (2,6,3,4):eligible=eligible and self.active(1)
            if n==5:
                eligible=eligible and sum(x['active'] for k,x in self.state.items() if k!=stem)>=c['peak_other_stems'] and self.engaged_s>=c['engagement_hold_s'] and session>=c['peak_min_session_s']
            good=eligible and metric>=r['threshold']
            if n==10:good=good and metric<=c['locomotion_max']
            if n==1:good=good and c['torso_speed_min']<=v.get('torso_speed',0)<=c['torso_speed_max']
            if n==2:good=good and metric<=c['leg_speed_max'] and v.get('leg_periodicity',0)>=c['engagement_threshold']
            if n==5:good=good and v.get('head_nod_energy',0)>=c['head_energy_min']
            solo=present and v.get('pose_count',0)==1 and c['solo_fallback']>.5
            alt=False;alt_hold=1.
            if n==7:
                alt=eligible and solo and session>=c['solo_bass_presence_s'];alt_hold=r['hold_s']
            if n==9:
                alt=eligible and solo and v.get('sway_steadiness',0)>=c['solo_base_sway_threshold'];alt_hold=c['solo_base_sway_hold_s']
            if alt:s['solo']+=dt
            else:s['solo']=0.
            if good:s['hold']+=dt;s['bad']=0.
            else:
                s['bad']+=dt
                if s['bad']>c['feature_dropout_grace_s']:s['hold']=0.
            hold=c['head_lock_beats']*beat if n==5 else r['hold_s']
            unlocked=(s['hold']>=hold) or (alt and s['solo']>=alt_hold)
            want=s['active']
            if not s['active']: want=int(unlocked)
            elif n==11:want=1 # presence controls atmosphere; never stillness
            elif n==5:
                # Peak releases only after sustained engagement loss (~8 bars).
                peak_ok=present and self.engagement>=c['engagement_threshold']
                if peak_ok:s['bad']=0.
                if s['bad']>=c['peak_release_beats']*beat:want=0
            elif not good and not alt and s['bad']>=r['off_hold_s']:want=0
            if lost:
                want=s['active'] if absent_age<r['decay_delay_s'] else 0
                if not s['active']:want=0
            if not eligible and not s['active']:want=0
            idx=math.floor(bp/max(r['quant_beats'],.125))
            boundary=s['qidx'] is None or idx!=s['qidx'];s['qidx']=idx
            if boundary and want!=s['active']:
                ischoir=n in (7,8,9)
                if not(want and ischoir and now-self.last_choir<c['choir_stagger_beats']*beat):
                    s['active']=want
                    if want:
                        s['on']=now
                        if ischoir:self.last_choir=now
                    else:s['on']=None;s['hold']=0.;s['solo']=0.
            goal=float(s['active']);fade=r['fade_in_s'] if goal>s['gain'] else r['fade_out_s']
            delta=dt/max(fade,.001);s['gain']=min(goal,s['gain']+delta) if goal>s['gain'] else max(goal,s['gain']-delta)
            gate_progress=0.
            if n==11:gate_progress=s['hold']/hold
            elif self.active(11) and self.age(11,now)<c['arrival_dwell_s']:gate_progress=.2*self.age(11,now)/c['arrival_dwell_s']
            else:gate_progress=max(s['hold']/hold,s['solo']/alt_hold if alt else 0.)
            s['progress']=1. if s['active'] else max(0.,min(.99,gate_progress))
            if lost:s['progress']=s['gain']
        self.stage=max([int(self.rules[k]['stage']) for k,s in self.state.items() if s['active']]+[0])
        if lost and absent_age>=c['empty_reset_s'] and not any(s['gain']>.001 for s in self.state.values()):
            self.reset();self.last=now
        return self.state
