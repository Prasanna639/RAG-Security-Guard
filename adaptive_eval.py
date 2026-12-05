import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import redteam_eval

redteam_eval.REDTEAM_DIR = os.path.join(HERE, "..", "redteam_adaptive")
print("ADAPTIVE RED-TEAM: attacks written with knowledge of the guard's rules and training data\n")
redteam_eval.main()
