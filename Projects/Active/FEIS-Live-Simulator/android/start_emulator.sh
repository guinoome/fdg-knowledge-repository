# Starts the emulator called "phone" and waits until Android answers. For GitHub's computers.
# usage: sh start_emulator.sh LOGFILE
# emulator_test.py calls this again when the emulator program itself has stopped.
for try in 1 2; do
  rm -rf "$ANDROID_AVD_HOME"/phone.avd/*.lock
  nohup "$ANDROID_HOME/emulator/emulator" -avd phone -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect -memory 3072 > "$1" 2>&1 < /dev/null &
  emulator=$!
  if timeout 240 "$ANDROID_HOME/platform-tools/adb" wait-for-device shell 'while [ "$(getprop sys.boot_completed)" != 1 ]; do sleep 2; done'; then
    for s in window_animation_scale transition_animation_scale; do "$ANDROID_HOME/platform-tools/adb" shell settings put global $s 0; done
    "$ANDROID_HOME/platform-tools/adb" shell input keyevent 82
    exit 0
  fi
  echo "Android did not start within 4 minutes, try $try of 2"
  kill -9 "$emulator"
  sleep 3
done
exit 1
