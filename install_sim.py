# install_sim.py - v3 - REAL simulations, keeps hierarchy
import os

FOLDERS = ["simulation","simulation/bio","simulation/physics","simulation/chem","simulation/earth","simulation/generic"]
for folder in FOLDERS:
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "__init__.py"), "w") as f:
        f.write(f"# {folder}\n")

FILES = {}

FILES["simulation/engine.py"] = open("simulation/engine.py").read() if False else '''
BANNED = ["arrow_diagram", "static_shape_with_labels", "flowchart"]
class BaseSim:
    def __init__(self):
        self.t = 0; self.particles = []; self.shapes = []; self.labels = []
    def update(self, dt): raise NotImplementedError
    def get_frame(self):
        return {"particles": self.particles, "shapes": self.shapes, "labels": self.labels, "t": self.t}
'''

FILES["simulation/physics/engine.py"] = '''
from simulation.engine import BaseSim
class EngineSim(BaseSim):
    def __init__(self):
        super().__init__(); self.cycle = 2.0; self.flash = 0
    def get_stroke(self):
        p = (self.t % self.cycle) / self.cycle
        return "INTAKE" if p < 0.25 else "COMPRESSION" if p < 0.5 else "POWER" if p < 0.75 else "EXHAUST"
    def update(self, dt):
        self.t += dt
        stroke = self.get_stroke()
        phase = ((self.t % self.cycle) % 0.5) / 0.5
        if stroke in ["INTAKE","POWER"]: piston_y = 0.5 + phase*0.5
        else: piston_y = 1.0 - phase*0.5
        if stroke == "POWER" and phase < 0.1: self.flash = 1.0
        else: self.flash = max(0, self.flash - dt*3)
        if stroke == "INTAKE":
            self.particles.append({"x":0.2,"y":0.1,"type":"fuel","color":"#3B82F6","vx":0.5,"vy":1.0})
        if stroke == "POWER":
            self.particles.append({"x":0.5,"y":0.3,"type":"explosion","color":"#F97316","vx":0,"vy":-1.5})
        for p in self.particles: p["x"]+=p.get("vx",0)*dt; p["y"]+=p.get("vy",0)*dt
        self.particles = [p for p in self.particles if 0 < p["y"] < 1.2][:100]
        self.shapes = [
            {"id":"cylinder","type":"rect","x":0.5,"y":0.5,"w":0.4,"h":0.8,"color":"#333333"},
            {"id":"piston","type":"rect","x":0.5,"y":piston_y,"w":0.34,"h":0.12,"color":"#888888"},
            {"id":"spark","type":"flash","intensity":self.flash},
            {"id":"intake","type":"valve","x":0.35,"y":0.1,"open":stroke=="INTAKE"},
            {"id":"exhaust","type":"valve","x":0.65,"y":0.1,"open":stroke=="EXHAUST"},
        ]
        self.labels = [{"text":stroke,"x":0.5,"y":0.05}]
        return self.get_frame()
    def get_narration_cues(self):
        return {"0.0":"Piston moves down, sucks fuel in. INTAKE.","0.5":"Piston squeezes fuel. COMPRESSION.","1.0":"SPARK! Explosion pushes piston down. POWER.","1.5":"Piston pushes smoke out. EXHAUST."}
'''

FILES["simulation/bio/heart.py"] = '''
import math, random
from simulation.engine import BaseSim
class HeartSim(BaseSim):
    def __init__(self):
        super().__init__()
        self.particles = [{"stage":random.choice(["body_to_right","right_to_lungs","lungs_to_left","left_to_body"]),"progress":random.random(),"x":0.5,"y":0.5,"color":"#EF4444"} for _ in range(80)]
    def scale(self, chamber, t):
        cycle = t % 0.8
        if "atrium" in chamber:
            return 0.75 + 0.25*math.cos((cycle/0.15)*math.pi) if cycle < 0.15 else 0.95 + 0.05*math.sin(cycle*8)
        else:
            return 0.65 + 0.35*math.cos(((cycle-0.15)/0.30)*math.pi) if 0.15 <= cycle < 0.45 else 0.92 + 0.08*math.sin(cycle*6)
    def update(self, dt):
        self.t += dt
        for p in self.particles:
            speed = 1.8 if 0.15 <= (self.t % 0.8) < 0.45 else 0.8
            p["progress"] += dt*speed*0.25
            if p["progress"] >= 1:
                order = ["body_to_right","right_to_lungs","lungs_to_left","left_to_body"]
                p["stage"] = order[(order.index(p["stage"])+1)%4]; p["progress"]=0
            p["x"] = 0.3 + p["progress"]*0.4 if "right" in p["stage"] else 0.6 + p["progress"]*0.3
            p["y"] = 0.3 + p["progress"]*0.4
            p["color"] = "#3B82F6" if "right" in p["stage"] or p["stage"]=="right_to_lungs" else "#EF4444"
        self.shapes = [
            {"id":"right_atrium","type":"ellipse","x":0.35,"y":0.3,"scale":self.scale("right_atrium",self.t),"color":"#3B82F6"},
            {"id":"left_atrium","type":"ellipse","x":0.65,"y":0.3,"scale":self.scale("left_atrium",self.t),"color":"#EF4444"},
            {"id":"right_ventricle","type":"ellipse","x":0.35,"y":0.65,"scale":self.scale("right_ventricle",self.t),"color":"#2563EB"},
            {"id":"left_ventricle","type":"ellipse","x":0.65,"y":0.65,"scale":self.scale("left_ventricle",self.t),"color":"#DC2626"},
        ]
        self.labels = [{"text":"HEART BEATING - 4 CHAMBERS","x":0.5,"y":0.05}]
        return self.get_frame()
'''

FILES["simulation/router.py"] = '''
import re
RULES = [(r"engine|piston|combustion","physics.engine.EngineSim"),(r"heart|blood|circulat|cardiac","bio.heart.HeartSim")]
def route_topic(title, desc=""):
    text=(title+" "+desc).lower()
    for pat, path in RULES:
        if re.search(pat, text): return path
    return "generic.particle_flow.ParticleFlowSim"
def get_simulation_for_topic(topic):
    path=route_topic(topic.get("title",""), topic.get("description",""))
    mod, cls = path.rsplit(".",1)
    m = __import__(f"simulation.{mod}", fromlist=[cls])
    return getattr(m, cls)()
'''

FILES["simulation/generic/particle_flow.py"] = '''
import random
from simulation.engine import BaseSim
class ParticleFlowSim(BaseSim):
    def __init__(self):
        super().__init__()
        self.particles=[{"x":random.random(),"y":random.random(),"color":"#10B981","vx":0.1,"vy":0.1} for _ in range(60)]
    def update(self, dt):
        self.t+=dt
        for p in self.particles:
            p["x"]+=p["vx"]*dt; p["y"]+=p["vy"]*dt
            if p["x"]>1 or p["x"]<0: p["vx"]*=-1
            if p["y"]>1 or p["y"]<0: p["vy"]*=-1
        self.shapes=[{"id":"system","type":"ellipse","x":0.5,"y":0.5,"scale":1.0,"color":"#111827"}]
        return self.get_frame()
'''

for path, content in FILES.items():
    with open(path, "w") as f: f.write(content)
    print(f"Updated {path}")
print("DONE - Real simulations installed, hierarchy kept")
'''

**3.** Commit changes

**4.** **Actions** > **run-install** > **Run workflow**

You should get green ✅ again, and now:
- `simulation/physics/engine.py` = real piston moving
- `simulation/bio/heart.py` = real 4 chambers beating
- Same hierarchy, no flattening

Tell me **"Real sims installed"** when you see green, and I'll give you the final step — wiring `produce_video.py` to use these instead of arrow diagrams for ALL topics.
