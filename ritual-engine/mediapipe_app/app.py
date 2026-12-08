#!/usr/bin/env python3
"""Ritual Engine camera -> MediaPipe -> eleven OSC feature channels."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import cv2

from camera import open_camera
from feature_extractor import FEATURE_NAMES, FeatureExtractor
from osc_sender import RitualOscSender
from pose_tracker import PoseTracker


BASE_DIR = Path(__file__).resolve().parent


def load_config(path: str | None) -> dict:
    config_path = Path(path).expanduser().resolve() if path else BASE_DIR / "config.json"
    with config_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def draw_debug(frame, raw_poses, features, fps):
    height, width = frame.shape[:2]
    connections = (
        (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),
        (11, 23), (12, 24), (23, 24), (23, 25), (24, 26),
    )
    for pose in raw_poses:
        for a, b in connections:
            if a < len(pose) and b < len(pose):
                pa, pb = pose[a], pose[b]
                cv2.line(frame, (int(pa.x * width), int(pa.y * height)),
                         (int(pb.x * width), int(pb.y * height)), (70, 220, 150), 2)
    y = 22
    cv2.putText(frame, f"Ritual Engine MediaPipe  {fps:4.1f} FPS", (12, y),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    for name in FEATURE_NAMES:
        y += 19
        cv2.putText(frame, f"{name:27s} {features[name]:.3f}", (12, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.43, (255, 220, 80), 1, cv2.LINE_AA)
    return frame


# --- Ritual arc motion features (2026-11-11) ---
from collections import deque
import math
import numpy as np

class RitualMotionFeatures:
    """Body-size normalized motion, correlation based rhythm (not motion spikes)."""
    def __init__(self, config):
        self.c=config['ritual_features'];self.history=deque();self.prev=None;self.cache={};self.checked=-1e9
        self.names=('locomotion','leg_speed','leg_periodicity','torso_rhythm','sway_steadiness','head_nod_energy','head_beat_lock','left_hand_held')
    def update(self,poses,now):
        c=self.c;out={k:0. for k in self.names}
        valid=[p for p in poses if len(p)>28 and min(p[i].visibility for i in (11,12,23,24))>=c['visibility_min']]
        if not valid:
            # Brief torso-visibility blips (hips at frame edge) keep the last rhythm reading.
            if now-getattr(self,'last_valid',-1e9)<c.get('invalid_grace_s',1.0):
                out.update(self.cache);return out
            self.history.clear();self.prev=None;self.cache={};return out
        self.last_valid=now
        # Continue nearest tracked torso instead of assuming stable detector ordering.
        def center(p):return ((p[23].x+p[24].x)/2,(p[23].y+p[24].y)/2)
        p=min(valid,key=lambda p:sum((a-b)**2 for a,b in zip(center(p),self.prev['hip']))) if self.prev else valid[0]
        hip=center(p);sx=(p[11].x+p[12].x)/2;sy=(p[11].y+p[12].y)/2
        scale=max(c['scale_min'],math.hypot(p[11].x-p[12].x,p[11].y-p[12].y))
        legs_valid=min(p[i].visibility for i in (25,26,27,28))>=c['visibility_min']
        head_valid=p[0].visibility>=c['visibility_min']
        legs=[(p[i].x-hip[0],p[i].y-hip[1]) for i in (25,26,27,28)]
        sample=dict(t=now,hip=hip,scale=scale,legs=legs,legs_valid=legs_valid)
        if self.prev:
            dt=now-self.prev['t'];jump=math.hypot(hip[0]-self.prev['hip'][0],hip[1]-self.prev['hip'][1])/scale
            if 0<dt<c['gap_reset_s'] and jump<c['identity_jump_max']:
                out['locomotion']=min(1.,jump/dt/c['locomotion_scale'])
                if legs_valid and self.prev['legs_valid']:
                    speed=sum(math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(legs,self.prev['legs']))/len(legs)/dt/scale
                    out['leg_speed']=min(1.,speed/c['leg_speed_scale'])
                else:
                    # Legs out of frame (laptop webcam): knee bounce shows up as vertical hip motion.
                    out['leg_speed']=min(1.,abs(hip[1]-self.prev['hip'][1])/dt/scale/c['leg_speed_scale'])
            elif dt>=c['gap_reset_s']:self.history.clear();self.cache={}
            # A single identity jump (misdetection) no longer wipes the rhythm history.
        self.prev=sample
        out['left_hand_held']=float(p[15].visibility>=c['visibility_min'] and p[15].y<p[11].y-c['left_raise_margin'])
        self.history.append((now,sy,hip[0],(p[0].y-sy)/scale if head_valid else float('nan'),sum(y for x,y in legs)/len(legs)/scale if legs_valid else float('nan'),scale,hip[1]/scale))
        while self.history and now-self.history[0][0]>c['history_s']:self.history.popleft()
        if now-self.checked>=c['analysis_interval_s']:
            self.checked=now;self.cache={k:0. for k in ('torso_rhythm','leg_periodicity','head_beat_lock','head_nod_energy','sway_steadiness')}
            a=np.array(self.history,dtype=float)
            if len(a)>8 and a[-1,0]-a[0,0]>=c['history_min_s']:
                ts=np.arange(a[0,0],a[-1,0],1/c['resample_hz']);scale_avg=max(c['scale_min'],float(np.mean(a[:,5])))
                def signal(col,normalized=False):
                    if not np.isfinite(a[:,col]).all():return None
                    v=np.interp(ts,a[:,0],a[:,col]);return v if normalized else v/scale_avg
                def periodic(v,periods,min_energy):
                    if v is None or len(v)<10:return 0.,0.
                    # Linear detrending removes steady translation / camera drift.
                    v=v-np.linspace(v[0],v[-1],len(v));v-=np.mean(v)
                    energy=float(np.std(v));score=0.
                    if energy<min_energy:return 0.,energy
                    for period in periods:
                        for factor in np.linspace(1-c['beat_tolerance'],1+c['beat_tolerance'],7):
                            lag=int(round(period*factor*c['resample_hz']))
                            if lag<2 or len(v)<lag*3:continue
                            x=v[:-lag];y=v[lag:];den=float(np.sqrt(np.dot(x,x)*np.dot(y,y)))
                            if den>1e-8:score=max(score,float(np.dot(x,y)/den))
                    return max(0.,min(1.,score)),energy
                beat=60/c['bpm'];periods=(beat/2,beat,beat*2)
                self.cache['torso_rhythm'],_=periodic(signal(1),periods,c['torso_energy_min'])
                legsig=signal(4,True)
                if legsig is None:legsig=signal(6,True)  # hip-bounce fallback
                self.cache['leg_periodicity'],_=periodic(legsig,periods,c['leg_energy_min'])
                self.cache['head_beat_lock'],energy=periodic(signal(3,True),periods,c['head_energy_floor'])
                self.cache['head_nod_energy']=min(1.,energy/c['head_energy_scale'])
                self.cache['sway_steadiness'],_=periodic(signal(2),(1.5,2.,2.5,3.,4.),c['sway_energy_min'])
        out.update(self.cache)
        return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config")
    parser.add_argument("--no-window", action="store_true")
    parser.add_argument("--camera", type=int)
    args = parser.parse_args()
    config = load_config(args.config)
    if args.camera is not None:
        config["camera_index"] = args.camera

    capture = open_camera(config)
    tracker = PoseTracker(config, BASE_DIR)
    extractor = FeatureExtractor(config)
    ritual = RitualMotionFeatures(config)
    sender = RitualOscSender(config["osc_host"], config["osc_port"])
    show_window = bool(config["show_debug_window"]) and not args.no_window
    last_frame = time.perf_counter()
    fps = 0.0
    frame_count = 0
    started = time.perf_counter()

    print(f"Sending eleven Ritual Engine channels to osc://{config['osc_host']}:{config['osc_port']}")
    print("Press Q in the debug window or Ctrl-C to stop.")
    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                raise RuntimeError("Camera stopped returning frames")
            if config.get("mirror", True):
                frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            poses, raw_poses = tracker.detect(rgb)
            now = time.perf_counter()
            features, diagnostics = extractor.update(poses, now)
            features.update(ritual.update(poses, now))
            frame_count += 1
            elapsed = now - started
            fps = frame_count / elapsed if elapsed > 0 else 0.0
            diagnostics.update({
                "camera_fps": fps,
                "frame_age_ms": (now - last_frame) * 1000.0,
                "heartbeat": elapsed,
            })
            last_frame = now
            sender.send(features, diagnostics)

            if show_window:
                cv2.imshow("Ritual Engine MediaPipe", draw_debug(frame, raw_poses, features, fps))
                if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                    break
    finally:
        tracker.close()
        capture.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

