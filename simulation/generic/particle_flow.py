import random
from simulation.engine import BaseSim

class ParticleFlowSim(BaseSim):
    def __init__(self):
        super().__init__()
        self.particles = []
        for _ in range(60):
            self.particles.append({
                'x': random.random(),
                'y': random.random(),
                'color': '#10B981',
                'vx': 0.1,
                'vy': 0.1
            })

    def update(self, dt):
        self.t += dt
        for p in self.particles:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            if p['x'] > 1 or p['x'] < 0:
                p['vx'] *= -1
            if p['y'] > 1 or p['y'] < 0:
                p['vy'] *= -1
        self.shapes = [
            {'id': 'system', 'x': 0.5, 'y': 0.5}
        ]
        return self.get_frame()
