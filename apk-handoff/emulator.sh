#!/bin/bash
# emulator.sh API IMAGE: start an emulator and wait for it
set -e
echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' | sudo tee /etc/udev/rules.d/99-kvm4all.rules
sudo udevadm control --reload-rules && sudo udevadm trigger --name-match=kvm
export ANDROID_AVD_HOME="$HOME/.android/avd"; mkdir -p "$ANDROID_AVD_HOME"
bin="$ANDROID_HOME/cmdline-tools/latest/bin"
img="system-images;android-$1;$2;x86_64"
(yes || true) | "$bin/sdkmanager" --install platform-tools emulator "$img" > sdk.log 2>&1 || { tail -20 sdk.log; exit 1; }
echo no | "$bin/avdmanager" create avd -n t -k "$img" --device pixel
nohup "$ANDROID_HOME/emulator/emulator" -avd t -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect -memory 3072 > emulator.log 2>&1 &
for i in $(seq 1 120); do
  [ "$("$ANDROID_HOME/platform-tools/adb" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && break; sleep 3
done
"$ANDROID_HOME/platform-tools/adb" shell getprop ro.build.version.release || { tail -30 emulator.log; exit 1; }
