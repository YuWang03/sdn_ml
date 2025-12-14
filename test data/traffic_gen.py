# traffic_gen.py (Slow & Stable Version)
import socket
import random
import time
import sys

def send_traffic(target_ip, count):
    print(f"Starting to generate {count} random flows to {target_ip}...")
    print("Mode: Stable (Slowed down to prevent Controller overflow)")
    
    # 建立 Socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    for i in range(count):
        # 隨機 Port (避開 4789 VXLAN)
        dst_port = random.randint(1000, 60000)
        if dst_port == 4789: dst_port = 4790
        
        try:
            message = f"Flow {i}".encode()
            sock.sendto(message, (target_ip, dst_port))
            
            # --- 關鍵修正：降速機制 ---
            # 每發送 10 個封包，就休息 0.002 秒
            # 這能讓 Ryu 有時間處理 Packet-In，避免卡死在 3000
            if i % 10 == 0:
                time.sleep(0.002)
                
            # 每 5000 筆顯示一次進度
            if i % 5000 == 0:
                print(f"Sent {i} / {count} flows...")
                
        except Exception as e:
            pass 

    sock.close()
    print("Done! generated {} flows.".format(count))

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 traffic_gen.py <target_ip> <count>")
        sys.exit(1)
    
    target_ip = sys.argv[1]
    count = int(sys.argv[2])
    send_traffic(target_ip, count)