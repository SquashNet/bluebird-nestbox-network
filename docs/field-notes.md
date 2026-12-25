# Koray's setup and test notes

Koray wrote these notes in fall 2026, and they stay in Koray's own words. Only the shared password and a MAC address were taken out. Some lines are out of date: to set up a Pi, use the [runbook](runbook.md).

```text
how to test connection
ssh camera14@10.42.0.1
sudo speedcheck run lab - replace lab with location
Wait about 2 minutes, join rp14 again
speedcheck show


supplies
voltage meter to test power draw when connected to battery just test pins and recording
my microsd card to usb c adapter to download and change configs on other pi
1 more battery


for every pi setup like this

Hostname: camera14
user: camera14
Default pass for all cameras: <shared default password>

national capital Washington dc
timezone: America/new-York
user

wifi open network rp14

enable ssh use password: <shared default password>

enable raspberry pi connect to connect to pi from anywhere when connected it is connected to
network dont know if neccassry or power concerns

i think remote access thru ssh is enough but UConn guest does not allow this, only ssh works
when connected to network of pi which kinda the defeats the purpose because the only purpose is
off whole time wake up from module then record in increments of 1 hr videos then begin uploading
to cloud like onedrive and done. for some of the raspberry pi's without good connection as the
reiciver is small we are thinking of having one pi just broadcast a network of UConn guest like
an extender and attach an attentat to that so the other pi's can connect to it around and upload
everything through that because buying an antenna for all of them wont be viable


also check map and tell where to drive to


first boot connect raspberry pi to hotspot done and winsows to hotspot

- ssh cameraN@cameran.local
pass: <shared default password>

cat /sys/class/net/wlan0/address - shows mac address for register - <MAC redacted>

sudo apt update
sudo apt install -y python3-picamera2 --no-install-recommends - updates packages
sudo apt install -y python3-opencv - camera library

sudo systemctl disable hciuart - turns off Bluetooth there is no Bluetooth on this module
sudo sed -i 's/^dtparam=audio=on/dtparam=audio=off/' /boot/firmware/config.txt - backup Bluetooth turn off
grep -E 'disable-bt|audio' /boot/firmware/config.txt - turns off audio

sudo nmcli device wifi hotspot ssid rpiN password ifname wlan0 - raspberry pi own hotspot

then on windows connect to hotspot
ipconfig
ssh cameran@10.42.0.1 if cannot connect ssh-keygen -R 10.42.0.1 then try again
nmcli connection show --active
sudo nmcli connection modify 'HOTSPOT-NAME' connection.autoconnect yes connection.autoconnect-priority 100
sudo reboot
```
