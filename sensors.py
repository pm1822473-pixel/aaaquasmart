import random

def read_water_flow():
    # Simulate water flow sensor (L/min)
    flow_rate = random.uniform(0.5, 10.0)
    return round(flow_rate, 2)

def detect_leak(flow_rate):
    if flow_rate > 8:
        return "⚠ Possible water leak detected!"
    else:
        return "Water flow is normal."