import requests
import argparse
import time
import json
import math
import numpy as np
import matplotlib.pyplot as plt

previous_error = 0.0
integral = 0.0
i = 0

time_steps = []
rover_current_angle_values = []
control_values = []
target_angle_values = []
scaled_values = []



#Define send_json for getting yaw in def get_yaw()
def send_json(payload):
    try:
        url = f"http://192.168.4.1/js?json={json.dumps(payload)}"
        response = requests.get(url, timeout = 0.2)
        return response.json()
    except Exception:
        return None
    
#GET http://192.168.4.1/js?json={"T":126}
def get_yaw():
    yaw_value = send_json({"T":126})
    if yaw_value and isinstance(yaw_value, dict): #Checks if data was recieved AND confirms it is a valid dictionary
        angle = yaw_value.get("y", yaw_value.get("yaw", 0.0))
        return angle

    print(f"\nCouldn't find angle of Rovers current position")
    return None

def inputAngle(rover_current_angle):
    
    print(f"Your current angle is {rover_current_angle}")
    print(" ")
    #Ask user for angle
    while True:
        try:
            target_angle = float(input(f"\nWhat Angle would you like the Rover to turn to? (0 to 180)(+ for left, - for right): "))
            break
        except ValueError:
            print(f"\nPlease enter valid value")
    
    print(f"\nTurning to {target_angle} degrees")
    parser = argparse.ArgumentParser(description='Http JSON Communication')
    parser.add_argument('ip', type=str, nargs='?', default='192.168.4.1', help='IP address')

    args = parser.parse_args()

    ip_addr = args.ip
    return target_angle

def sourceAngleTurn(target_angle,rover_current_angle,dt):
    
    print(f"[For Debug] - Turning to {target_angle}")
    time.sleep(2.0)
    while True:
        #diff = (target_angle - rover_current_angle + 180) % 360-180
        rover_current_angle = round(get_yaw())
        control, error = PIDOutput(target_angle,rover_current_angle,previous_error,integral, dt)
        #if abs(error) <= tolerance:
                    #break
        #print(f"Diff: {diff}")
            
        if error > 1: #if the angle is negative it turns one direction (closest to that numbers sign)
            
            send_json({"T": 1, "L": control, "R": -control})
                
            print(f"[For Debug] - Yaw: {rover_current_angle} - Power: {control}" )
                
        elif error < 1: #if the angle is positive it turns the other direction (closest to that numbers sign)
            
            send_json({"T": 1, "L": -control, "R": control})
                
            print(f"[For Debug] - Yaw: {rover_current_angle} - Power: {control}")
        else:
            print("Already at Angle!")
                
        if target_angle ==rover_current_angle:
            break
def forwardMovement():
    rover_current_angle = round(get_yaw())
    send_json({"T": 1, "L": 0, "R": 0})
    print(f"\nRover Now At {rover_current_angle}")
    time.sleep(3.0)
    print("Going Forward Now!")
    left_forward = 0.0
    right_forward = 0.0
    
    distance = 0
    while distance != 5.000000000000002:
        control = PIDOutput(target_angle,rover_current_angle,previous_error,integral, dt)
        if error < 0:
            left_forward = control + 0.25
            right_forward = 0.25
            send_json({"T": 1, "L": left_forward, "R": right_forward})
            rover_current_angle = round(get_yaw())
            print(f"[For Debug] - Yaw: {rover_current_angle}")
            print(f"[For Debug] - Distance: {distance}")
        elif error > 0:
            left_forward = 0.25
            right_forward = control + 0.25
            send_json({"T": 1, "L": left_forward, "R": right_forward})
            rover_current_angle = round(get_yaw())
            print(f"[For Debug] - Yaw: {rover_current_angle}")
            print(f"[For Debug] - Distance: {distance}")
        else:
            left_forward = 0.25
            right_forward = 0.25
            send_json({"T": 1, "L": left_forward, "R": right_forward})
            rover_current_angle = round(get_yaw())
            print(f"[For Debug] - Yaw: {rover_current_angle}")
            print(f"[For Debug] - Distance: {distance}")
        distance +=0.2

        if distance == 5.000000000000002:
            break

    print("Great Success!")
    print(f"Final Angle: {rover_current_angle}")
       

def PIDOutput(setpoint,cv,previous_error,integral, dt):

    global i

    kp = 1.5    #PID Parameters
    ki = 0.5
    kd = 0.0
    
    error = ((setpoint - cv + 180) % 360-180) #PID Loop
    print(f"Error: {error}")
    integral += error * dt
    derviative = (error - previous_error) / dt
    control = kp* error +ki * integral + kd * derviative

    previous_error = error                             #updates the error
    scaled = math.tanh(control/500)                #keeps the PID output between -1 and 1

    time_steps.append(i*dt)                                 #graphs for PID output
    rover_current_angle_values.append(cv)
    control_values.append(control)
    target_angle_values.append(setpoint)
    scaled_values.append(scaled)

    i += 1
    
    return scaled, error

def main():
    global previous_error
    global integral 
    
    dt = 0.1
    
    
    prev_time = None
    current_time =time.time()

    if prev_time is None:
        dt = 0.05
    else:
        dt = current_time - prev_time
        if dt <= 0.0:
            dt = 0.001
        prev_time = current_time
        
    
    rover_current_angle = round(get_yaw()) #Displays rovers current yaw angle
    
    target_angle = inputAngle(rover_current_angle)

    sourceAngleTurn(target_angle,rover_current_angle,dt)
    
    forwardMovement()
    
    #Graphing Output of PID and Current/Target Angles
    plt.figure("Graph 1 - Rover Current/Target Angle", figsize=(6,4))
    plt.plot(time_steps, rover_current_angle_values, label='Current Angle')
    plt.plot(time_steps, target_angle_values, label='Target Angle')
    plt.title("Rover Angle")
    plt.xlabel("Time (s)")
    plt.ylabel("Degrees (o)")
    plt.grid(True)

    plt.figure("Graph 2 - PID Output", figsize=(6,4))
    plt.plot(time_steps, control_values)
    plt.title("PID Output")
    plt.xlabel("Time (s)")
    plt.grid(True)

    plt.figure("Graph 3 - PID Scaled Output", figsize=(6,4))
    plt.plot(time_steps, scaled_values)
    plt.title("PID Scaled Output")
    plt.xlabel("Time (s)")
    plt.grid(True)
    
    plt.show()
if __name__ == "__main__":
    main()
