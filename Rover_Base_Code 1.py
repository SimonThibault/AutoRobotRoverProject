import requests
import argparse
import time
import json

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

def main():
    #Displays rovers current yaw angle
    rover_current_angle = get_yaw()
    print(f"Your current angle is {rover_current_angle}")
    print(" ")
    
    #Ask user for angle
    while True:
        try:
            angle_input = input(f"\nWhat Angle would you like the Rover to turn at? (+ for left, - for right): ")
            angle_turn = float(angle_input)
            break
        except ValueError:
            print(f"\nPlease enter valid value")
    
    print(f"\nTurning {angle_turn} degrees")
    parser = argparse.ArgumentParser(description='Http JSON Communication')
    parser.add_argument('ip', type=str, nargs='?', default='192.168.4.1', help='IP address')

    args = parser.parse_args()

    ip_addr = args.ip

    target_angle = round(angle_turn + rover_current_angle) #Rounding to make it so its not so precise ex: 30.21312 -> 30
    print(f"[For Debug] - Turning to {target_angle}")
    time.sleep(2.0)

    if target_angle < 0: #if the angle is negative it turns one direction (closest to that numbers sign)
        while rover_current_angle != target_angle:
            send_json({"T": 1, "L": 0.25, "R": -0.25})
            rover_current_angle = round(get_yaw())
            print(f"[For Debug] - Yaw: {rover_current_angle}")
            if rover_current_angle == target_angle:
                break
    else: #if the angle is positive it turns the other direction (closest to that numbers sign)
        while rover_current_angle != target_angle:
            send_json({"T": 1, "L": -0.25, "R": 0.25})
            rover_current_angle = round(get_yaw())
            print(f"[For Debug] - Yaw: {rover_current_angle}")
            if rover_current_angle == target_angle:
                break

    send_json({"T": 1, "L": 0, "R": 0})
    print(f"\nRover Now At {rover_current_angle}")
    time.sleep(3.0)
    print("Going Forward Now!")

    distance = 0
    while distance != 5.000000000000002:
        send_json({"T": 1, "L": -0.25, "R": -0.25})
        rover_current_angle = round(get_yaw())
        print(f"[For Debug] - Yaw: {rover_current_angle}")
        print(f"[For Debug] - Distance: {distance}")
        distance +=0.2

        if distance == 5.000000000000002:
            break

    print("Great Success!")
    print(f"Final Angle: {rover_current_angle}")


if __name__ == "__main__":
    main()
