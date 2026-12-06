# install_sim.py - TEST - creates one file to prove it works
import os
print("Starting install...")
os.makedirs("simulation/physics", exist_ok=True)
os.makedirs("simulation/bio", exist_ok=True)
with open("simulation/engine.py", "w") as f:
    f.write("# test engine\nclass BaseSim:\n    pass\n")
with open("simulation/router.py", "w") as f:
    f.write("# test router\n")
with open("simulation/physics/engine.py", "w") as f:
    f.write("# test engine sim\n")
with open("simulation/bio/heart.py", "w") as f:
    f.write("# test heart sim\n")
print("DONE - files created")
print(os.listdir("simulation"))
