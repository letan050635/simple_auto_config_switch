# Script Tự Động Cấu Hình Network Topology

Script Python tự động cấu hình sw_core và sw theo sơ đồ mạng VLAN với DHCP, STP, NAT.

## Yêu Cầu

- Python 3.7+
- Thư viện `netmiko`
- SSH đã được cấu hình trên cả 2 switch (theo file `setup_ssh.txt`)
- Máy chạy script có thể SSH vào sw_core

## Cài Đặt

```bash
# Tạo virtual environment (tùy chọn)
python -m venv .venv

# Kích hoạt venv (Windows)
.venv\Scripts\activate

# Cài đặt netmiko
pip install netmiko
```

## Cấu Hình Trước Khi Chạy

1. **Cấu hình SSH trên switch** - Thực hiện các lệnh trong file `setup_ssh.txt`
2. **Kiểm tra IP** - Đảm bảo IP trong `config_network.py` khớp với switch của bạn
3. **Test SSH** - Thử SSH vào sw_core từ máy chạy script

## Chạy Script

```bash
python config_network.py
```

## Kết Quả

Script sẽ tự động:
- ✅ Tạo VLAN 10 (QUAN_LY) và VLAN 11 (VAN_PHONG)
- ✅ Cấu hình Trunk giữa sw_core ↔ sw
- ✅ Cấu hình Access port cho VPC3 (VLAN 10) và VPC4 (VLAN 11)
- ✅ DHCP Server cho cả 2 VLAN
- ✅ STP với sw_core làm Root Bridge
- ✅ NAT/Internet qua sw_core

## Kiểm Tra Sau Khi Chạy

```bash
# Trên sw_core
show ip int brief
show ip dhcp binding
show ip nat translations
show spanning-tree

# Trên VPC3/VPC4
ping 8.8.8.8
```
