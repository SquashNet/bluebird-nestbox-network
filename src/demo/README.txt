NESTBOX FINAL DEMO: FILES FOR THE TWO microSD CARDS
===================================================

camera11 = the RELAY. At every boot it joins UCONN-GUEST (its MAC address is
           registered) and shares it as the WPA2 network "nestrelay"
           (192.168.77.1). Its own hotspot: rpi11.
camera10 = the CAMERA Pi. At every boot it joins nestrelay, listens for remote
           commands (ntfy.sh), and uploads video to Dropbox through camera11.
           Its own hotspot: rpi10.

This worked in the live demo on December 17, 2026. What to show, and what to do
if something goes wrong: docs/final-demo.md in the repo.


WHERE THE FILES GO
------------------
Put the card in the laptop. Windows shows only one drive for it, named
"bootfs" (the card's boot partition). Copy this whole "nestbox-demo" folder
onto it, so you have:

    bootfs:\nestbox-demo\install.sh   (and the other files)

On the Pi that folder is:

    /boot/firmware/nestbox-demo/      (Raspberry Pi OS Bookworm or newer)
    /boot/nestbox-demo/               (older Raspberry Pi OS: use this if the
                                       first path doesn't exist)

Do this for BOTH cards. Then, on each card, open nestbox-demo\demo.conf in
Notepad and fill in RELAY_PASSWORD (8 to 63 characters, the same on both
cards, not your NetID password). Leave the rest as it is.

Only on camera10's card, also put into bootfs:\nestbox-demo\ :
  - rclone.conf (the Dropbox sign-in, step 1)
  - the rclone package, if camera10 doesn't have rclone (step 2)
  - optional: a backup clip named demo.mp4 (uploaded only if the camera fails)

Eject the card safely ("Eject" in File Explorer) before pulling it out.

Don't edit install.sh or the other scripts in Notepad.


STEP 1. DROPBOX ON THE LAPTOP (proves the account works)
--------------------------------------------------------
a) Download rclone for Windows: https://downloads.rclone.org/rclone-current-windows-amd64.zip
   Unzip it; open PowerShell in the folder that has rclone.exe.
b) Sign in (a browser opens; log in to the Dropbox account for the project
   and click Allow):
       .\rclone.exe config create dropbox dropbox
c) Test it:
       .\rclone.exe lsd dropbox:
       .\rclone.exe mkdir dropbox:nestbox-demo
d) Find the sign-in file:
       .\rclone.exe config file
   It prints a path like C:\Users\YOU\AppData\Roaming\rclone\rclone.conf.
   Copy that file into bootfs:\nestbox-demo\ on camera10's card.
   install.sh moves it onto the Pi and deletes it from the card. It holds the
   Dropbox sign-in: never put it in the repo or send it to anyone.

STEP 2. RCLONE FOR camera10
---------------------------
If "command -v rclone" on camera10 prints nothing, put the package for
camera10's system in bootfs:\nestbox-demo\ (find which with:
dpkg --print-architecture):
    armhf (32-bit): https://downloads.rclone.org/rclone-current-linux-arm-v7.deb
    arm64 (64-bit): https://downloads.rclone.org/rclone-current-linux-arm64.deb
Not sure? Put both. install.sh installs only that one package (no system
upgrade, no internet needed).

STEP 3. A WORKING CAMERA ON camera10 (do this first on the Pi)
--------------------------------------------------------------
a) With camera10 OFF: use a camera module and a Pi Zero cable that worked on
   another Pi. The Zero end of the cable is the narrow one; its metal contacts
   face the board. Push each connector's latch fully closed.
b) On the card (Notepad, bootfs:\config.txt), check:
       camera_auto_detect=1        is there
       dtoverlay=vc4-kms-v3d       is there
       start_x=1                   is NOT there
c) Boot camera10, join rpi10, run ssh camera10@10.42.0.1, then:
       sudo bash /boot/firmware/nestbox-demo/install.sh camera
       final-demo camera
   "the camera works" at the end means done. If it says the camera is busy,
   autorecord.service holds it (install.sh turns that off). Other errors: the
   camera table at the end of docs/runbook.md in the repo.

STEP 4. camera11 (THE RELAY)
----------------------------
Boot camera11, join rpi11, run ssh camera11@10.42.0.1, then:
    sudo bash /boot/firmware/nestbox-demo/install.sh relay
    sudo reboot
About 2 minutes after boot, the network "nestrelay" appears.

STEP 5. camera10 JOINS THE RELAY
--------------------------------
On camera10 (still on rpi10): sudo reboot
About 1 minute after boot it leaves rpi10 and joins nestrelay by itself.

STEP 6. CHECK EVERYTHING, THEN REHEARSE
---------------------------------------
Laptop: join "nestrelay" (the relay password). Then in PowerShell:
    ssh camera11@192.168.77.1
    final-demo check
camera10 is listed under the devices with its 192.168.77.X address. In a second
PowerShell window:
    ssh camera10@192.168.77.X
    final-demo check
    final-demo dropbox     (Dropbox through the relay)
Then run the whole demo: "final-demo" on camera11 (Demos 1 and 2, direct), and
"final-demo" on camera10 (Demos 1 to 4 and the finale). It pauses between demos
and prints the laptop commands for Demo 3 and the finale.


TURNING IT OFF
--------------
- For one boot: put an empty file named STOP in bootfs:\nestbox-demo\ (from
  Windows). The Pi then stays on its own hotspot. Delete STOP to turn the demo
  back on.
- For good: sudo bash /boot/firmware/nestbox-demo/install.sh undo
  (also turns autorecord.service back on if install.sh turned it off).
- Stop the relay now: sudo nestrelay stop (camera11).
  Send camera10 home now: sudo relayprobe leave (camera10).
- Logs: journalctl -u nestbox-relay -u nestbox-join -u nestbox-cmdlisten
        /var/log/nestrelay/relay.log (camera11)
