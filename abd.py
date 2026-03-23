from ppadb.client import Client as AdbClient
import socket
import subprocess



# device_connection = client.remote_connect("127.0.0.1", mon_port)
# # print(f"{}")
# if device_connection:
#     device = client.device(f"127.0.0.1:{mon_port}")


# print(f"{device}")
# if not device:
#     print("Pas possible")
# else:
#     device.shell("input tap 500 500")
def init_adb():
    device = None
    compteur = 0
    port = []
    devices = []
    subprocess.run([r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe", f"start-server"], capture_output=True, text=False)
    client = AdbClient(host="127.0.0.1", port=5037)

    for i in range(5555, 5700):
        
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.1)
        result = s.connect_ex(('127.0.0.1', i))
        
        if compteur == 2:
            # for j in range(len(port)):
                # print(f"127.0.0.1:{port[j]}")
            s.close()
            break
        if result == 0 :
            port.append(i)
            compteur += 1
            continue
        
        s.close()

    compteur = 0


    for p in port:
        c = client.remote_connect(f"127.0.0.1",p)
        if c:
            device = client.device(f"127.0.0.1:{p}")
            devices.append(device)
            # print(f"{device}")
            compteur += 1
        else:
            print("Aucun Emulateur trouver")
            device_rep = None
            return device_rep
    print(f"\n🔍​ Emulateur trouver (2 max):")
    if compteur == 1:
        print(f"​✅​ Connecter sur le port : 127.0.0.1:{port[0]}")
        subprocess.run([r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe", f"connect 127.0.0.1:{p}"], capture_output=True, text=False)
        device_rep = devices[0]
        return device_rep
        pass
    if compteur > 1:
        print(f"\n1 |Emmulateur 127.0.0.1:{port[0]} \n")
        print(f"\n2 |Emmulateur 127.0.0.1:{port[1]} \n")
        rep = int(input("Choisiser l'emulateur (ex 1):"))
        device_rep = devices[rep-1]
        print(f"​✅​ Connecter sur le port : 127.0.0.1:{port[rep-1]}")
        subprocess.run([r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe", f"connect 127.0.0.1:{port[rep-1]}"], capture_output=True, text=False)
        return device_rep
