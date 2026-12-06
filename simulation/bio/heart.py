import math
import random
from simulation.engine import BaseSim

class HeartSim(BaseSim):
    def __init__(self):
        super().__init__()
        self.particles = []
        for _ in range(80):
            stage = random.choice([
                'body_to_right',
                'right_to_lungs',
                'lungs_to_left',
                'left_to_body'
            ])
            self.particles.append({
                'stage': stage,
                'progress': random.random(),
                'x': 0.5,
                'y': 0.5,
                'color': '#EF4444'
            })

    def scale(self, chamber, t):
        cycle = t % 0.8
        if 'atrium' in chamber:
            if cycle < 0.15:
                return 0.75 + 0.25 * math.cos((cycle / 0.15) * math.pi)
            return 0.95 + 0.05 * math.sin(cycle * 8)
        if 0.15 <= cycle < 0.45:
            return 0.65 + 0.35 * math.cos(((cycle - 0.15) / 0.30) * math.pi)
        return 0.92 + 0.08 * math.sin(cycle * 6)

    def update(self, dt):
        self.t += dt
        for p in self.particles:
            p['progress'] += dt * 0.25
            if p['progress'] >= 1:
                order = [
                    'body_to_right',
                    'right_to_lungs',
                    'lungs_to_left',
                    'left_to_body'
                ]
                idx = order.index(p['stage'])
                p['stage'] = order[(idx + 1) % 4]
                p['progress'] = 0
            p['x'] = 0.3 + p['progress'] * 0.4
            p['y'] = 0.3 + p['progress'] * 0.4
            if 'right' in p['stage']:
                p['color'] = '#3B82F6'
            else:
                p['color'] = '#EF4444'
        self.shapes = [
            {'id': 'right_atrium', 'x': 0.35, 'y': 0.3, 'scale': self.scale('right_atrium', self.t)},
            {'id': 'left_atrium', 'x': 0.65, 'y': 0.3, 'scale': self.scale('left_atrium', self.t)},
            {'id': 'right_ventricle', 'x': 0.35, 'y': 0.65, 'scale': self.scale('right_ventricle', self.t)},
            {'id': 'left_ventricle', 'x': 0.65, 'y': 0.65, 'scale': self.scale('left_ventricle', self.t)},
        ]
        self.labels = [{'text': 'HEART BEATING', 'x': 0.5, 'y': 0.05}]
        return self.get_frame()
