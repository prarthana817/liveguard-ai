import time

# If using Raspberry Pi:
try:
    from gpiozero import MotionSensor
    pir = MotionSensor(4)  # GPIO Pin 4
except ImportError:
    pir = None

def detect_motion_sensor():
    if pir:
        pir.wait_for_motion()
        print("Motion detected by PIR sensor!")
        return True
    else:
        # যদি hardware না থাকে, simulation
        print("Simulated motion detected.")
        time.sleep(1)
        return True