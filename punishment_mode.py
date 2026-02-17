import os
import time
import subprocess
import threading
import ctypes


class PunishmentMode:
    def __init__(self, audio_file=None, video_file=None):
        self.audio_file = audio_file
        self.video_file = video_file
        self.is_active = False
        self.media_process = None
        self.lock = threading.Lock()

    def lock_screen(self):
        try:
            ctypes.windll.user32.LockWorkStation()
        except Exception as e:
            print(f"Screen lock failed: {e}")

    def set_max_volume(self):
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None
            )
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            volume.SetMasterVolumeLevelScalar(1.0, None)
            print("Volume set to maximum.")
        except Exception:
            # Fallback: use PowerShell to set volume
            try:
                ps_cmd = (
                    'Add-Type -TypeDefinition \'using System.Runtime.InteropServices;'
                    '[Guid("5CDF2C82-841E-4546-9722-0CF74078229A"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]'
                    'interface IAudioEndpointVolume { void a(); void b(); void c(); void d();'
                    '[PreserveSig] int SetMasterVolumeLevelScalar(float fLevel, System.Guid pguidEventContext);}\'; '
                    '$obj = [System.Runtime.InteropServices.Marshal]::GetActiveObject("MMDeviceEnumerator"); '
                    'nircmd.exe setsysvolume 65535'
                )
                subprocess.run(
                    ['powershell', '-Command',
                     '[System.Media.SystemSounds]::Beep.Play(); '
                     '$wshShell = New-Object -comObject WScript.Shell; '
                     'For ($i=0; $i -lt 50; $i++) { $wshShell.SendKeys([char]175) }'],
                    timeout=3, capture_output=True
                )
            except Exception as e2:
                print(f"Volume control failed: {e2}")

    def play_media(self):
        target = self.video_file or self.audio_file
        if target and os.path.exists(target):
            try:
                self.media_process = subprocess.Popen(
                    ['ffplay', '-autoexit', '-nodisp', target],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            except FileNotFoundError:
                # ffplay not found, try Windows Media Player
                try:
                    self.media_process = subprocess.Popen(
                        ['powershell', '-Command',
                         f'(New-Object Media.SoundPlayer "{target}").PlaySync()'],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                except Exception as e:
                    print(f"Media playback failed: {e}")

    def stop_media(self):
        if self.media_process:
            try:
                self.media_process.terminate()
                self.media_process.wait(timeout=2)
            except Exception:
                try:
                    self.media_process.kill()
                except Exception:
                    pass
            self.media_process = None

    def activate(self):
        with self.lock:
            if self.is_active:
                return
            self.is_active = True
            print("PUNISHMENT MODE ACTIVATED!")
            self.set_max_volume()
            self.lock_screen()
            self.play_media()

    def deactivate(self):
        with self.lock:
            if not self.is_active:
                return
            self.is_active = False
            print("Punishment mode deactivated.")
            self.stop_media()

    def cleanup(self):
        self.deactivate()