#!/bin/bash
# install.sh: sets up one Pi for the final demo. Run it from the card's boot
# partition over SSH (on Raspberry Pi OS Bookworm or newer that is
# /boot/firmware; on older systems /boot):
#
#   sudo bash /boot/firmware/nestbox-demo/install.sh relay    on camera11
#   sudo bash /boot/firmware/nestbox-demo/install.sh camera   on camera10
#   sudo bash /boot/firmware/nestbox-demo/install.sh check    what's set up (changes nothing)
#   sudo bash /boot/firmware/nestbox-demo/install.sh undo     removes the boot services
#
# relay:  installs nestrelay and speedcheck, makes sure the UCONN-GUEST profile
#         uses the built-in (registered) MAC address, and adds
#         nestbox-relay.service: at every boot camera11 joins UCONN-GUEST and
#         shares it as the WPA2 network "nestrelay" (192.168.77.1).
# camera: installs relayprobe, speedcheck, cmdlisten and final-demo, saves the
#         nestrelay network, installs rclone and the Dropbox sign-in if they are
#         in this folder, turns off autorecord.service (it holds the camera),
#         and adds nestbox-join.service (joins nestrelay at boot) and
#         nestbox-cmdlisten.service (remote commands through ntfy.sh).
# Both roles also install final-demo. Nothing starts until you reboot.
# Nothing here upgrades the system or installs packages from the internet.

set -u
HERE=$(cd "$(dirname "$0")" && pwd)
R=${NESTBOX_TEST_ROOT:-}          # empty on a Pi; a temp folder in tests
BIN=$R/usr/local/bin
UNITS=$R/etc/systemd/system
CONF=$R/etc/nestbox-demo.conf
SECRET=$R/etc/nestbox-demo.secret
AUTOREC_MARK=$R/etc/nestbox-demo.autorecord-was-on
CARD_CONF=$HERE/demo.conf
SCRIPTS="nestrelay relayprobe speedcheck cmdlisten nestbox-boot final-demo"
PROBLEMS=0

say()  { echo "$*"; }
ok()   { echo "  OK    $*"; }
warn() { echo "  CHECK $*"; PROBLEMS=$((PROBLEMS + 1)); }
die()  { echo "STOPPED: $*" >&2; exit 1; }

get() {  # FILE KEY: the value of KEY=value (last one wins), quotes and CRs removed
    sed -n "s/^[[:space:]]*$2[[:space:]]*=//p" "$1" 2>/dev/null | tr -d '\r' | tail -n 1 |
        sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' -e 's/^"\(.*\)"$/\1/' -e "s/^'\(.*\)'$/\1/"
}

setval() {  # FILE KEY VALUE: replaces KEY's line, or adds it; drops Windows line ends
    local tmp
    tmp=$(mktemp) || return 1
    K="$2" V="$3" awk 'BEGIN { k = ENVIRON["K"]; v = ENVIRON["V"]; done = 0 }
        { sub(/\r$/, "") }
        $0 ~ "^[ \t]*" k "[ \t]*=" { if (!done) print k "=" v; done = 1; next }
        { print }
        END { if (!done) print k "=" v }' "$1" > "$tmp" && cat "$tmp" > "$1"
    rm -f "$tmp"
}

setting() {  # KEY DEFAULT: the card's value, else the value saved on the Pi, else DEFAULT
    local v
    v=$(get "$CARD_CONF" "$1")
    [ -n "$v" ] || v=$(get "$CONF" "$1")
    echo "${v:-$2}"
}

have() { command -v "$1" >/dev/null 2>&1; }

hotspot() {  # this Pi's own hotspot profile: the AP profile on wlan0 now, else any saved AP profile
    local name
    name=$(nmcli -g GENERAL.CONNECTION device show wlan0 2>/dev/null | head -n 1)
    if [ -n "$name" ] && [ "$(nmcli -g 802-11-wireless.mode connection show "$name" 2>/dev/null)" = ap ] &&
       [ "$name" != nestrelay-ap ]; then
        echo "$name"; return
    fi
    nmcli -t -f NAME,TYPE connection show 2>/dev/null | while IFS=: read -r name type; do
        [ "$type" = 802-11-wireless ] && [ "$name" != nestrelay-ap ] || continue
        if [ "$(nmcli -g 802-11-wireless.mode connection show "$name" 2>/dev/null)" = ap ]; then
            echo "$name"; break
        fi
    done
}

install_scripts() {
    local s
    mkdir -p "$BIN"
    for s in $SCRIPTS; do
        [ -f "$HERE/$s" ] || die "$HERE/$s is missing: copy the whole nestbox-demo folder again."
        if [ -f "$BIN/$s" ] && ! tr -d '\r' < "$HERE/$s" | cmp -s - "$BIN/$s" && [ ! -f "$BIN/$s.before-demo" ]; then
            cp -p "$BIN/$s" "$BIN/$s.before-demo"
            say "  Kept the old $BIN/$s as $s.before-demo"
        fi
        tr -d '\r' < "$HERE/$s" > "$BIN/$s" && chmod 755 "$BIN/$s" || die "Could not install $s."
    done
    ok "scripts in $BIN: $SCRIPTS"
}

install_unit() {  # NAME: copies the unit file and enables it for the next boot
    mkdir -p "$UNITS"
    tr -d '\r' < "$HERE/$1" > "$UNITS/$1" || die "Could not install $1."
    chmod 644 "$UNITS/$1"
    systemctl daemon-reload
    systemctl enable "$1" >/dev/null 2>&1 && ok "$1 starts at every boot" || warn "could not enable $1"
}

need_tools() {  # TOOL...: names missing tools with the one package each needs
    local t pkg missing=""
    for t in "$@"; do
        have "$t" && continue
        case $t in
            iw) pkg=iw ;; curl) pkg=curl ;; ping) pkg=iputils-ping ;; nmcli) pkg=network-manager ;;
            python3) pkg=python3 ;; *) pkg=$t ;;
        esac
        missing="$missing $pkg"
    done
    if [ -n "$missing" ]; then
        warn "missing:$missing. With internet (phone hotspot): sudo apt install -y$missing"
    else
        ok "tools: $*"
    fi
}

save_conf() {  # ROLE USER HOTSPOT
    local tmp
    tmp=$(mktemp) || die "mktemp failed"
    {
        echo "# Written by install.sh $(date '+%Y-%m-%d %H:%M'). Rerun install.sh to change."
        echo "ROLE=$1"
        echo "USER_NAME=$2"
        echo "HOTSPOT=$3"
        echo "CARD_DIR=$HERE"
        echo "UPLINK=$(setting UPLINK UCONN-GUEST)"
        echo "NTFY_TOPIC=$(setting NTFY_TOPIC '')"
        echo "DROPBOX_REMOTE=$(setting DROPBOX_REMOTE dropbox)"
        echo "DROPBOX_FOLDER=$(setting DROPBOX_FOLDER nestbox-demo)"
        echo "JOIN_MINUTES=$(setting JOIN_MINUTES 480)"
        echo "CLIP_SECONDS=$(setting CLIP_SECONDS 10)"
    } > "$tmp"
    mkdir -p "$(dirname "$CONF")"
    cat "$tmp" > "$CONF" && chmod 644 "$CONF"
    rm -f "$tmp"
    ok "settings saved in $CONF"
}

relay_password() {  # sets PW to the password on the card (checked), or empty
    PW=$(get "$CARD_CONF" RELAY_PASSWORD)
    if [ -n "$PW" ] && { [ ${#PW} -lt 8 ] || [ ${#PW} -gt 63 ]; }; then
        die "RELAY_PASSWORD in $CARD_CONF must be 8 to 63 characters."
    fi
}

clear_card_password() {
    if [ -n "$(get "$CARD_CONF" RELAY_PASSWORD)" ]; then
        setval "$CARD_CONF" RELAY_PASSWORD "" && ok "emptied RELAY_PASSWORD on the card (it's saved on the Pi)"
    fi
}

# ---- relay (camera11) ----

do_relay() {
    local user=$1 pw uplink spot
    say "Setting up $(hostname) as the RELAY (joins $(setting UPLINK UCONN-GUEST), shares it as nestrelay)."
    need_tools python3 nmcli iw curl ping
    install_scripts
    relay_password; pw=$PW
    if [ -n "$pw" ]; then
        (umask 077; mkdir -p "$(dirname "$SECRET")"; printf 'RELAY_PASSWORD=%s\n' "$pw" > "$SECRET")
        chmod 600 "$SECRET"
        ok "relay password saved in $SECRET (root only)"
    elif [ -n "$(get "$SECRET" RELAY_PASSWORD)" ]; then
        ok "keeping the relay password already saved in $SECRET"
    else
        die "Put the relay password in $CARD_CONF (RELAY_PASSWORD=...) and run this again."
    fi
    uplink=$(setting UPLINK UCONN-GUEST)
    if ! nmcli connection show "$uplink" >/dev/null 2>&1; then
        if [ "$uplink" = UCONN-GUEST ]; then
            nmcli connection add type wifi ifname wlan0 con-name UCONN-GUEST ssid UCONN-GUEST \
                autoconnect no 802-11-wireless.cloned-mac-address permanent >/dev/null &&
                ok "made the UCONN-GUEST profile" || die "Could not make the UCONN-GUEST profile."
        else
            die "No saved WiFi profile named $uplink. Make it first, or set UPLINK=UCONN-GUEST."
        fi
    fi
    nmcli connection modify "$uplink" 802-11-wireless.cloned-mac-address permanent connection.autoconnect no \
        && ok "$uplink uses the built-in (registered) MAC address and doesn't start on its own" \
        || warn "could not set $uplink to the built-in MAC address"
    if "$BIN/nestrelay" check | sed 's/^/        /'; [ "${PIPESTATUS[0]}" = 0 ]; then
        ok "nestrelay check: this radio can be a client and an access point at once"
    else
        warn "nestrelay check says this radio can't relay (see above); camera11 can't be the relay"
    fi
    if have nft || have iptables; then ok "nft or iptables found (shared mode needs one)"; else warn "no nft or iptables: camera10's traffic can't be passed on"; fi
    spot=$(hotspot)
    [ -n "$spot" ] && ok "own hotspot: $spot (nestrelay comes back to it after a stop or a failure)" \
        || warn "no hotspot profile found; after 'nestrelay stop' this Pi has no hotspot"
    save_conf relay "$user" "$spot"
    install_unit nestbox-relay.service
    clear_card_password
    say ""
    say "Done. Reboot to start the relay: sudo reboot"
    say "About 2 minutes after boot the network 'nestrelay' appears. Laptop: join it, then"
    say "ssh $user@192.168.77.1 and run: final-demo check"
    say "If nestrelay never appears, this Pi went back to $spot: ssh $user@10.42.0.1, then"
    say "  journalctl -u nestbox-relay; tail /var/log/nestrelay/relay.log"
}

# ---- camera (camera10) ----

install_rclone() {
    local arch deb
    if have rclone; then ok "rclone $(rclone version 2>/dev/null | head -n 1 | awk '{print $2}')"; return; fi
    arch=$(dpkg --print-architecture 2>/dev/null)
    case $arch in
        armhf) deb=$HERE/rclone-current-linux-arm-v7.deb ;;
        arm64) deb=$HERE/rclone-current-linux-arm64.deb ;;
        *) deb="" ;;
    esac
    if [ -n "$deb" ] && [ -f "$deb" ]; then
        dpkg -i "$deb" >/dev/null && ok "installed rclone from $(basename "$deb")" || warn "dpkg could not install $(basename "$deb")"
    else
        warn "rclone is missing. This Pi is $arch: put $(basename "${deb:-rclone-current-linux-ARCH.deb}") from https://downloads.rclone.org/ in this folder and run install.sh again"
    fi
}

install_rclone_conf() {  # USER: moves the sign-in from the card to the Pi
    local home dest
    home=$(getent passwd "$1" | cut -d: -f6)
    [ -n "$home" ] || { warn "no home folder for $1"; return; }
    dest=$R$home/.config/rclone/rclone.conf
    if [ -f "$HERE/rclone.conf" ]; then
        mkdir -p "$(dirname "$dest")"
        [ -f "$dest" ] && cp -p "$dest" "$dest.before-demo"
        tr -d '\r' < "$HERE/rclone.conf" > "$dest"
        chown -R "$1:$1" "$R$home/.config/rclone" 2>/dev/null
        chmod 600 "$dest"
        rm -f "$HERE/rclone.conf"
        ok "Dropbox sign-in moved to $dest (and deleted from the card)"
    fi
    check_rclone_conf "$1"
}

check_rclone_conf() {  # USER: is the sign-in on the Pi? Changes nothing
    local home remote
    home=$(getent passwd "$1" | cut -d: -f6)
    remote=$(setting DROPBOX_REMOTE dropbox)
    if grep -q "^\[$remote\]" "$R$home/.config/rclone/rclone.conf" 2>/dev/null; then
        ok "rclone remote '$remote' is set up for $1"
    elif [ -f "$HERE/rclone.conf" ]; then
        warn "the Dropbox sign-in is still on the card: 'install.sh camera' moves it to the Pi"
    else
        warn "no rclone remote '$remote' for $1: copy rclone.conf from the laptop into this folder (README step 1) and run install.sh again"
    fi
}

stop_autorecord() {
    [ "$(setting STOP_AUTORECORD yes)" = yes ] || { ok "STOP_AUTORECORD=no: leaving autorecord.service alone"; return; }
    if systemctl cat autorecord.service >/dev/null 2>&1; then
        if systemctl is-enabled --quiet autorecord.service 2>/dev/null || systemctl is-active --quiet autorecord.service; then
            touch "$AUTOREC_MARK"
            systemctl disable --now autorecord.service >/dev/null 2>&1
            ok "turned off autorecord.service (it holds the camera). 'install.sh undo' turns it back on"
        else
            ok "autorecord.service is already off"
        fi
    fi
}

camera_check() {
    local cam out
    cam=$(command -v rpicam-hello || command -v libcamera-hello)
    if [ -z "$cam" ]; then warn "no rpicam-hello or libcamera-hello: the camera software is missing (runbook, step 2)"; return; fi
    out=$(timeout 30 "$cam" --list-cameras 2>&1)
    if echo "$out" | grep -q '^[0-9] : '; then
        ok "camera found: $(echo "$out" | grep '^[0-9] : ' | head -n 1 | sed 's/^[0-9] : //')"
    else
        warn "no camera found. Output: $(echo "$out" | tail -n 2 | tr '\n' ' ')(fix the camera first: README step 3)"
    fi
}

do_camera() {
    local user=$1 pw topic spot
    say "Setting up $(hostname) as the CAMERA Pi (joins nestrelay, takes commands, uploads to Dropbox)."
    need_tools python3 nmcli iw curl ping
    install_scripts
    relay_password; pw=$PW
    if [ -n "$pw" ]; then
        "$BIN/relayprobe" setup "$pw" >/dev/null && ok "saved the nestrelay network (WPA2, doesn't start on its own)" \
            || die "relayprobe setup failed."
    elif nmcli connection show nestrelay >/dev/null 2>&1; then
        ok "keeping the nestrelay network already saved"
    else
        die "Put the relay password in $CARD_CONF (RELAY_PASSWORD=...) and run this again."
    fi
    topic=$(setting NTFY_TOPIC "")
    if [ -z "$topic" ]; then
        topic=nestbox-$(tr -dc a-z0-9 < /dev/urandom | head -c 16)
        setval "$CARD_CONF" NTFY_TOPIC "$topic"
        ok "new ntfy topic $topic (also written to demo.conf on the card)"
    else
        ok "ntfy topic $topic"
    fi
    spot=$(hotspot)
    [ -n "$spot" ] || die "No hotspot profile found on this Pi. Make rpi10 first (runbook), then run this again."
    ok "own hotspot: $spot ('home' and the end of relayprobe come back to it)"
    install_rclone
    install_rclone_conf "$user"
    stop_autorecord
    camera_check
    save_conf camera "$user" "$spot"
    setval "$CONF" NTFY_TOPIC "$topic"
    install_unit nestbox-cmdlisten.service
    if [ "$(setting AUTO_JOIN yes)" = yes ]; then
        install_unit nestbox-join.service
    else
        systemctl disable nestbox-join.service >/dev/null 2>&1
        ok "AUTO_JOIN=no: join by hand with: sudo relayprobe join 480"
    fi
    clear_card_password
    say ""
    say "Done. Now, before rebooting:"
    say "  final-demo camera      records a 3 s test clip and a photo (no upload)"
    say "Then reboot: sudo reboot. About 1 minute after boot camera10 leaves $spot and joins"
    say "nestrelay (if the relay isn't up, it comes back to $spot after about 10 minutes)."
    say "Your ntfy topic: $topic"
}

# ---- check and undo ----

do_check() {
    local role
    role=$(get "$CONF" ROLE)
    say "$(hostname): role ${role:-not installed}, card folder $HERE"
    for s in $SCRIPTS; do [ -x "$BIN/$s" ] && ok "$s installed" || warn "$s not installed"; done
    for u in nestbox-relay nestbox-join nestbox-cmdlisten; do
        [ -f "$UNITS/$u.service" ] && say "  $u: $(systemctl is-enabled $u 2>/dev/null), $(systemctl is-active $u 2>/dev/null)"
    done
    [ -e "$HERE/STOP" ] && say "  STOP file on the card: the services do nothing at boot"
    say "  wlan0: $(nmcli -g GENERAL.CONNECTION device show wlan0 2>/dev/null | head -n 1)"
    [ "$role" = camera ] && { camera_check; check_rclone_conf "$(get "$CONF" USER_NAME)"; }
    return 0
}

do_undo() {
    local u
    for u in nestbox-relay nestbox-join nestbox-cmdlisten; do
        systemctl disable --now "$u.service" >/dev/null 2>&1
        rm -f "$UNITS/$u.service"
    done
    systemctl daemon-reload
    ok "removed the demo's boot services"
    if [ -f "$AUTOREC_MARK" ]; then
        systemctl enable autorecord.service >/dev/null 2>&1 && ok "autorecord.service turned back on (starts at the next boot)"
        rm -f "$AUTOREC_MARK"
    fi
    say "The scripts in $BIN and the WiFi profiles stay. A running relay: sudo nestrelay stop."
    say "A camera Pi on nestrelay: sudo relayprobe leave."
}

# ---- main ----

[ "$(id -u)" = 0 ] || [ -n "$R" ] || die "Run it with sudo: sudo bash $0 ${1:-relay|camera}"
USER_NAME=${SUDO_USER:-}
case "${1:-}" in
    relay|camera)
        [ -n "$USER_NAME" ] && [ "$USER_NAME" != root ] || die "Run it with sudo from your own login (camera10 or camera11), not as root."
        [ -f "$CARD_CONF" ] || die "No demo.conf next to install.sh."
        "do_$1" "$USER_NAME"
        ;;
    check) do_check ;;
    undo) do_undo ;;
    *) die "Usage: sudo bash $0 relay|camera|check|undo" ;;
esac
if [ "$PROBLEMS" -gt 0 ]; then
    say ""
    say "$PROBLEMS line(s) marked CHECK above need attention."
fi
exit 0
