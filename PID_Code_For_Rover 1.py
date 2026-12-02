import requests
import argparse
import time
import json
import numpy as np
import matplotlib.pyplot as plt

#GET http://192.168.4.1/js?json={"T":126}
def get_yaw():
    yaw_value = send_json({"T":126})
    if yaw_value and isinstance(yaw_value, dict): #Checks if data was recieved AND confirms it is a valid dictionary
        angle = yaw_value.get("y", yaw_value.get("yaw", 0.0))
        return angle

    print(f"\nCouldn't find angle of Rovers current position")
    return None

def main():
    target_angle = 90
    rover_current_angle = 0
    previous_error = 0 
    integral = 0 
    dt = 0.1
    time_steps = []
    rover_current_angle_values = []
    control_values = []
    target_angle_values = []    
    control_output_values = []
    
    for i in range(100):
        control, error, integral = maintain_Angle_PID(target_angle,rover_current_angle, previous_error, integral, dt)
        rover_current_angle += control * dt
        previous_error = error
        control_output = max(-1.0, min(control, 1.0))

        time_steps.append(i*dt)
        rover_current_angle_values.append(rover_current_angle)
        control_values.append(control)
        target_angle_values.append(target_angle)
        control_output_values.append(control_output)

        time.sleep(dt)

    #plt.plot(time_steps, rover_current_angle_values)
    #plt.plot(time_steps, control_values)
    #plt.plot(time_steps, target_angle_values)
    plt.plot(time_steps, control_output_values)
    plt.show()
    print(time_steps)
    print(pv_values)
    print(control_values)
    print(setpoint_values)
    
    
def maintain_Angle_PID(setpoint, cv, previous_error, integral, dt):
    kp = 5.0
    ki = 0
    kd = 0
    error = setpoint - cv
    integral += error * dt
    derviative = (error - previous_error) / dt
    control = kp* error +ki * integral + kd * derviative
    return control, error, integral 





if __name__ == "__main__":
    main()
