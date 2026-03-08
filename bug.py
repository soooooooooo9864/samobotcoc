from ppadb.client import Client as AdbClient




client = AdbClient(host="127.0.0.1", port=5037)
current_frame = None 
devices = client.devices()

if len(devices) == 0:
    print("No device found")
    quit()

for d in devices:
    print(f"Emulator : {d.serial}")