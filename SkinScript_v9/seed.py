import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from src.utils.data_manager import seed_demo_data
seed_demo_data("demo")
print("Demo data seeded.")
