Create a Flutter Android App - NETWORK PINGING MONITOR for Seoyon Plant.

DESIGN: Dark theme BG #0E1921, Panel #152631, Card #1C303E, Green #55E6B5 for UP, Red #FF737D for DOWN, Yellow #FFC857, Blue #53C7FF. 2-column Grid.

GROUPS TABS: SEOYON, ELIAS, SHAKHTI, CCTV NVRs, CUSTOM, WEBSITES

DEVICES PRELOADED:
SEOYON: Core Switch 172.22.100.254, Database-1 172.22.151.201, Database-2 172.22.151.202, VS-1 172.22.151.162, VS-2 172.22.151.163, NetApp-1 172.22.151.170, NetApp-2 172.22.151.171, SAN 1 172.22.151.180, SAN 2 172.22.151.181, Jio WAN 115.247.221.1, BSNL WAN 117.252.82.43, SIS 172.22.151.152, AD Server 172.22.151.161, Veritas 172.22.151.140, ALC-1 172.22.151.159, ALC-2 172.22.151.158, NAS-Storage 172.22.151.100, Firewall 172.22.150.1
ELIAS: Elias Firewall 172.22.100.2, Elias JIO 115.245.47.98, Elias BSNL 117.206.87.98, Elias MES PC-1 172.22.98.15
SHAKHTI: Shakthi Firewall 172.22.94.1, Shakthi Core Switch 172.22.94.254, Shakthi JIO 115.241.210.66, Shakthi BSNL 61.1.165.190, Shakthi VLAN 94 172.22.94.254, VLAN 95 172.22.95.254, VLAN 96 172.22.96.254, VLAN 97 172.22.97.254, MES PC-1 172.22.96.206, MES PC-2 172.22.96.221, Desktop-1 172.22.95.105, Desktop-2 172.22.95.106
CCTV NVRs: NVR 1 172.22.158.11, NVR 2 172.22.158.12, NVR 3 172.22.158.13, NVR 4 172.22.158.14, NVR 5 172.22.158.17, NVR 6 172.22.158.19, NVR 7 172.22.158.16, NVR 8 172.22.158.20, NVR 9 172.22.158.8, NVR 10 172.22.158.9

FEATURES:
1. Ping every 1 sec, real-time. Pause/Resume. Show Sent/Success/Failed/Loss%.
2. Search by Name/IP. Status Filter ALL/UP/DOWN.
3. ADD DEVICE IN ANY GROUP: + button -> Form Device Name, IP, Group Dropdown (default = current tab). + Create New Group option. Save to SharedPreferences, persists after restart. Device appears in that group tab only.
4. Long Press Card -> Delete / Edit / Open CMD.
5. MOBILE CMD: Tap card -> Black screen, auto ping -t, shows Reply / Request timed out. Bottom input to type ping <any IP>.
6. WEBSITES TAB: Check every 10 sec - Speed Test fast.com, Google, CKD Portal ckd.gia.net.in, KMI Portal kvn.kiaindia.net, Invoice einvoice1.gst.gov.in, SCM Portal scm.seoyonehap.com. Show UP/DOWN + HTTP Code. Tap to open browser.
7. Works on Plant WiFi.

BUILD: flutter pub get, flutter build apk --release
APK: build/app/outputs/flutter-apk/app-release.apk