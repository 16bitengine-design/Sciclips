import re

RULES = [
    (r'engine|piston', 'physics.engine.EngineSim'),
    (r'heart|blood', 'bio.heart.HeartSim'),
    (r'fertiliz|egg|sperm', 'bio.fertilization.FertilizationSim'),
]

def route_topic(title, desc=''):
    text = (title + ' ' + desc).lower()
    for pat, path in RULES:
        if re.search(pat, text):
            return path
    return 'generic.particle_flow.ParticleFlowSim'

def get_simulation_for_topic(topic):
    path = route_topic(topic.get('title',''), topic.get('description',''))
    mod, cls = path.rsplit('.', 1)
    m = __import__(f'simulation.{mod}', fromlist=[cls])
    return getattr(m, cls)()
