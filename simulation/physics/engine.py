from simulation.engine import BaseSim

class EngineSim(BaseSim):
    def __init__(self):
        super().__init__()
        self.cycle = 2.0
        self.flash = 0

    def get_stroke(self):
        p = (self.t % self.cycle) / self.cycle
        if p < 0.25:
            return 'INTAKE'
        if p < 0.5:
            return 'COMPRESSION'
        if p < 0.75:
            return 'POWER'
        return 'EXHAUST'

    def update(self, dt):
        self.t += dt
        stroke = self.get_stroke()
        phase = ((self.t % self.cycle) % 0.5) / 0.5
        if stroke in ['INTAKE', 'POWER']:
            piston_y = 0.5 + phase * 0.5
        else:
            piston_y = 1.0 - phase * 0.5
        if stroke == 'POWER' and phase < 0.1:
            self.flash = 1.0
        else:
            self.flash = max(0, self.flash - dt * 3)
        self.shapes = [
            {'id': 'piston', 'y': piston_y},
            {'id': 'spark', 'intensity': self.flash},
        ]
        self.labels = [{'text': stroke, 'x': 0.5, 'y': 0.05}]
        return self.get_frame()
