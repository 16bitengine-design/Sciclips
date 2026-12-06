# install_sim.py - v4 FIXED - No nested triple quotes, keeps hierarchy
import os

FOLDERS = ["simulation","simulation/bio","simulation/physics","simulation/chem","simulation/earth","simulation/generic"]
for folder in FOLDERS:
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "__init__.py"), "w") as f:
        f.write("# " + folder + "\n")

def write(path, lines):
    content = "\n".join(lines) + "\n"
    with open(path, "w") as f:
        f.write(content)
    print(f"Updated {path}")

# --- simulation/engine.py ---
write("simulation/engine.py", [
    "class BaseSim:",
    "    def __init__(self):",
    "        self.t = 0",
    "        self.particles = []",
    "        self.shapes = []",
    "        self.labels = []",
    "    def update(self, dt):",
    "        raise NotImplementedError",
    "    def get_frame(self):",
    "        return {'particles': self.particles, 'shapes': self.shapes, 'labels': self.labels, 't': self.t}",
])

# --- simulation/router.py ---
write("simulation/router.py", [
    "import re",
    "RULES = [",
    "    (r'engine|piston|combustion', 'physics.engine.EngineSim'),",
    "    (r'heart|blood|circulat|cardiac', 'bio.heart.HeartSim'),",
    "    (r'fertiliz|egg|sperm|zygote|conception', 'bio.fertilization.FertilizationSim'),",
    "]",
    "def route_topic(title, desc=''):",
    "    text = (title + ' ' + desc).lower()",
    "    for pat, path in RULES:",
    "        if re.search(pat, text):",
    "            return path",
    "    return 'generic.particle_flow.ParticleFlowSim'",
    "def get_simulation_for_topic(topic):",
    "    path = route_topic(topic.get('title',''), topic.get('description',''))",
    "    mod, cls = path.rsplit('.', 1)",
    "    m = __import__(f'simulation.{mod}', fromlist=[cls])",
    "    return getattr(m, cls)()",
])

# --- simulation/physics/engine.py ---
write("simulation/physics/engine.py", [
    "from simulation.engine import BaseSim",
    "class EngineSim(BaseSim):",
    "    def __init__(self):",
    "        super().__init__()",
    "        self.cycle = 2.0",
    "        self.flash = 0",
    "    def get_stroke(self):",
    "        p = (self.t % self.cycle) / self.cycle",
    "        return 'INTAKE' if p < 0.25 else 'COMPRESSION' if p < 0.5 else 'POWER' if p < 0.75 else 'EXHAUST'",
    "    def update(self, dt):",
    "        self.t += dt",
    "        stroke = self.get_stroke()",
    "        phase = ((self.t % self.cycle) % 0.5) / 0.5",
    "        piston_y = 0.5 + phase*0.5 if stroke in ['INTAKE','POWER'] else 1.0 - phase*0.5",
    "        self.flash = 1.0 if stroke == 'POWER' and phase < 0.1 else max(0, self.flash - dt*3)",
    "        if stroke == 'INTAKE':",
    "            self.particles.append({'x':0.2,'y':0.1,'type':'fuel','color':'#3B82F6','vx':0.5,'vy':1.0})",
    "        if stroke == 'POWER':",
    "            self.particles.append({'x':0.5,'y':0.3,'type':'explosion','color':'#F97316','vx':0,'vy':-1.5})",
    "        for p in self.particles:",
    "            p['x'] += p.get('vx',0)*dt",
    "            p['y'] += p.get('vy',0)*dt",
    "        self.particles = [p for p in self.particles if 0 < p['y'] < 1.2][:100]",
    "        self.shapes = [",
    "            {'id':'cylinder','type':'rect','x':0.5,'y':0.5,'w':0.4,'h':0.8,'color':'#333333'},",
    "            {'id':'piston','type':'rect','x':0.5,'y':piston_y,'w':0.34,'h':0.12,'color':'#888888'},",
    "            {'id':'spark','type':'flash','intensity':self.flash},",
    "        ]",
    "        self.labels = [{'text':stroke,'x':0.5,'y':0.05}]",
    "        return self.get_frame()",
    "    def get_narration_cues(self):",
    "        return {'0.0':'Piston moves down, sucks fuel in. INTAKE.','0.5':'Piston squeezes fuel. COMPRESSION.','1.0':'SPARK! Explosion pushes piston down. POWER.','1.5':'Piston pushes smoke out. EXHAUST.'}",
])

# --- simulation/bio/heart.py ---
write("simulation/bio/heart.py", [
    "import math, random",
    "from simulation.engine import BaseSim",
    "class HeartSim(BaseSim):",
    "    def __init__(self):",
    "        super().__init__()",
    "        self.particles = [{'stage':random.choice(['body_to_right','right_to_lungs','lungs_to_left','left_to_body']),'progress':random.random(),'x':0.5,'y':0.5,'color':'#EF4444'} for _ in range(80)]",
    "    def scale(self, chamber, t):",
    "        cycle = t % 0.8",
    "        if 'atrium' in chamber:",
    "            return 0.75 + 0.25*math.cos((cycle/0.15)*math.pi) if cycle < 0.15 else 0.95 + 0.05*math.sin(cycle*8)",
    "        else:",
    "            return 0.65 + 0.35*math.cos(((cycle-0.15)/0.30)*math.pi) if 0.15 <= cycle < 0.45 else 0.92 + 0.08*math.sin(cycle*6)",
    "    def update(self, dt):",
    "        self.t += dt",
    "        for p in self.particles:",
    "            p['progress'] += dt*0.25",
    "            if p['progress'] >= 1:",
    "                order = ['body_to_right','right_to_lungs','lungs_to_left','left_to_body']",
    "                p['stage'] = order[(order.index(p['stage'])+1)%4]",
    "                p['progress'] = 0",
    "            p['x'] = 0.3 + p['progress']*0.4",
    "            p['y'] = 0.3 + p['progress']*0.4",
    "            p['color'] = '#3B82F6' if 'right' in p['stage'] else '#EF4444'",
    "        self.shapes = [",
    "            {'id':'right_atrium','type':'ellipse','x':0.35,'y':0.3,'scale':self.scale('right_atrium',self.t),'color':'#3B82F6'},",
    "            {'id':'left_atrium','type':'ellipse','x':0.65,'y':0.3,'scale':self.scale('left_atrium',self.t),'color':'#EF4444'},",
    "            {'id':'right_ventricle','type':'ellipse','x':0.35,'y':0.65,'scale':self.scale('right_ventricle',self.t),'color':'#2563EB'},",
    "            {'id':'left_ventricle','type':'ellipse','x':0.65,'y':0.65,'scale':self.scale('left_ventricle',self.t),'color':'#DC2626'},",
    "        ]",
    "        self.labels = [{'text':'HEART BEATING - 4 CHAMBERS','x':0.5,'y':0.05}]",
    "        return self.get_frame()",
])

# --- simulation/bio/fertilization.py ---
write("simulation/bio/fertilization.py", [
    "import math, random",
    "from simulation.engine import BaseSim",
    "class FertilizationSim(BaseSim):",
    "    def __init__(self):",
    "        super().__init__()",
    "        self.egg = {'x':0.7,'y':0.5,'size':0.12}",
    "        self.sperms = [{'x':0.1,'y':0.3+random.random()*0.4,'vx':0.15,'alive':True} for _ in range(50)]",
    "        self.stage = 0",
    "        self.fert_time = 0",
    "    def update(self, dt):",
    "        self.t += dt",
    "        if self.stage == 0:",
    "            for s in self.sperms:",
    "                if s['alive']:",
    "                    s['x'] += s['vx']*dt",
    "                    s['y'] += math.sin(self.t*10 + s['x']*20)*0.001",
    "                    if abs(s['x'] - self.egg['x']) < 0.05:",
    "                        s['alive'] = False",
    "                        self.stage = 1",
    "                        self.fert_time = self.t",
    "        else:",
    "            self.egg['x'] += 0.02*dt",
    "            elapsed = self.t - self.fert_time",
    "            self.stage = 1 if elapsed < 1 else 2 if elapsed < 2 else 4 if elapsed < 3 else 8",
    "        self.particles =
