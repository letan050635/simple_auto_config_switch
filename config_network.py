from netmiko import ConnectHandler

sw_core = {
    "device_type": "cisco_ios",
    "host": "192.168.23.143",  
    "username": "fiv",
    "password": "123",
    "secret": "chuyenquyen",
}

commands = [
    # --- PHẦN 1: Tạo VLAN và IP Gateway (SVI) ---
    "vlan 10", "name QUAN_LY",
    "vlan 11", "name VAN_PHONG",
    "exit",
    
    # Đặt IP làm Gateway cho các máy con
    "interface vlan 10", "ip address 192.168.10.1 255.255.255.0", "no shutdown",
    "interface vlan 11", "ip address 192.168.11.1 255.255.255.0", "no shutdown",

    # --- PHẦN 2: Cấu hình cổng cho VPC cắm trực tiếp ---
    # Cổng e0/0 cắm VPC3 -> Thuộc VLAN 10
    "interface e0/0", 
    "switchport mode access", 
    "switchport access vlan 10", 
    "spanning-tree portfast", # Giúp PC nhận IP ngay lập tức
    "no shutdown",
    
    # Cổng e0/1 cắm VPC4 -> Thuộc VLAN 11
    "interface e0/1", 
    "switchport mode access", 
    "switchport access vlan 11", 
    "spanning-tree portfast", 
    "no shutdown",

    # --- PHẦN 3: Cấu hình Uplink ra Internet ---
    "interface e0/2", 
    "no switchport",     
    "ip address dhcp",   
    "ip nat outside",     
    "no shutdown",

    # --- PHẦN 4: Dịch vụ DHCP & Routing ---
    "ip routing", 
    
    # DHCP cho VLAN 10
    "ip dhcp pool POOL_VLAN10",
    "network 192.168.10.0 255.255.255.0",
    "default-router 192.168.10.1",
    "dns-server 8.8.8.8",
    
    # DHCP cho VLAN 11
    "ip dhcp pool POOL_VLAN11",
    "network 192.168.11.0 255.255.255.0",
    "default-router 192.168.11.1",
    "dns-server 8.8.8.8",

    # --- PHẦN 5: NAT (Để VPC vào được mạng) ---
    "access-list 100 permit ip 192.168.10.0 0.0.0.255 any",
    "access-list 100 permit ip 192.168.11.0 0.0.0.255 any",
    "ip nat inside source list 100 interface e0/2 overload",
    
    # Đánh dấu chiều NAT trong
    "interface vlan 10", "ip nat inside",
    "interface vlan 11", "ip nat inside",
    
    # Route mặc định (Để đẩy gói tin ra e0/2 nếu cổng này chưa nhận Gateway qua DHCP)
    "ip route 0.0.0.0 0.0.0.0 e0/2 192.168.23.1" 
]

def main():
    print(f"\n--- Đang kết nối tới sw_core ({sw_core['host']}) ---")
    try:
        # Kết nối
        net_connect = ConnectHandler(**sw_core)
        net_connect.enable()
        print(" [✓] Đã đăng nhập thành công!")

        # Gửi lệnh
        print(f" -> Đang đẩy {len(commands)} dòng lệnh cấu hình...")
        output = net_connect.send_config_set(commands)
        
        # Lưu lại
        net_connect.save_config()
        print(" [✓] Cấu hình hoàn tất. Đã lưu vào bộ nhớ.")
        
        # In ra log để kiểm tra nếu cần
        # print(output) 
        
        net_connect.disconnect()

    except Exception as e:
        print(f" [!] Lỗi xảy ra: {e}")

if __name__ == "__main__":
    main()