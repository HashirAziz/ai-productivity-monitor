import os
import time
import subprocess
import threading
import ctypes
from pathlib import Path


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
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            volume.SetMasterVolumeLevelScalar(1.0, None)
        except Exception as e:
            print(f"Volume control failed: {e}")
    
    def play_media(self):
        if self.video_file and os.path.exists(self.video_file):
            try:
                self.media_process = subprocess.Popen(
                    ['ffplay', '-autoexit', '-nodisp', self.video_file],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            except Exception as e:
                print(f"Video playback failed: {e}")
        elif self.audio_file and os.path.exists(self.audio_file):
            try:
                self.media_process = subprocess.Popen(
                    ['ffplay', '-autoexit', '-nodisp', self.audio_file],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            except Exception as e:
                print(f"Audio playback failed: {e}")
    
    def stop_media(self):
        if self.media_process:
            try:
                self.media_process.terminate()
                self.media_process.wait(timeout=2)
            except:
                try:
                    self.media_process.kill()
                except:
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
            print("Punishment mode deactivated")
            self.stop_media()
    
    def cleanup(self):
        self.deactivate()