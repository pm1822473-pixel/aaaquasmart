import time
from sensors import read_water_flow, detect_leak

print("AquaSmart Water Monitoring System Started")

while True:
    flow = read_water_flow()
    status = detect_leak(flow)

    print(f"Current water flow: {flow} L/min")
    print(status)
    print("----------------------")

    time.sleep(5)