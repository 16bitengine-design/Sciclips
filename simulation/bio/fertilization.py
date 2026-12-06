import math
import random
from simulation.engine import BaseSim

class FertilizationSim(BaseSim):
    def __init__(self):
        super().__init__()
        self.egg = {'x': 0.7, 'y': 0.5, 'size': 0.12}
        self.sperms = []
        for _ in range(50):
            self.sperms.append({
                'x': 0.1,
                'y': 0.3 + random.random() * 0.4,
                'vx': 0.15,
                'alive': True
            })
        self.stage = 0
        self.fert_time = 0

    def update(self, dt):
        self.t += dt
        if self.stage == 0:
            for s in self.sperms:
                if s['alive']:
                    s['x'] += s['vx'] * dt
                    s['y'] += math.sin(self.t * 10) * 0.001
                    if abs(s['x'] - self.egg['x']) < 0.05:
                        s['alive'] = False
                        self.stage = 1
                        self.fert_time = self.t
        else:
            self.egg['x'] += 0.02 * dt
            elapsed = self.t - self.fert_time
            if elapsed < 1:
                self.stage = 1
            elif elapsed < 2:
                self.stage = 2
            elif elapsed < 3:
                self.stage = 4
            else:
                self.stage = 8
        self.particles = []
        for s in self.sperms:
            if s['alive']:
                self.particles.append({
                    'x': s['x'],
                    'y': s['y'],
                    'type': 'sperm',
                    'color': '#3B82F6'
                })
        self.shapes = [
            {'id': 'egg', 'x': self.egg['x'], 'y': self.egg['y']},
            {'id': 'zygote', 'count': self.stage},
        ]
        if self.stage == 0:
            txt = 'SPERM SWIMMING TO EGG'
        else:
            txt = 'FERTILIZED! DIVIDING'
        self.labels = [{'text': txt, 'x': 0.5, 'y': 0.05}]
        return self.get_frame()

    def get_narration_cues(self):
        return {
            '0.0': 'Many sperm cells swim toward one egg cell.',
            '1.0': 'One sperm joins with the egg. This is fertilization.',
            '2.0': 'The cell starts to divide. One becomes two.',
            '3.0': 'The dividing cells travel to the womb.'
        }
