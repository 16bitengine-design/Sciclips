class BaseSim:
    def __init__(self):
        self.t = 0
        self.particles = []
        self.shapes = []
        self.labels = []
    def update(self, dt):
        raise NotImplementedError
    def get_frame(self):
        return {
            'particles': self.particles,
            'shapes': self.shapes,
            'labels': self.labels,
            't': self.t
        }
