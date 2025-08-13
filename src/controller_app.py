import pygame
import time
from kivy.app import App
from kivy.uix.label import Label
from threading import Thread
from farm_ng.canbus.client import CanBusClient
from farm_ng.canbus.messages import DriveCommand

class ControllerThread(Thread):
    def __init__(self, client, update_ui_callback):
        super().__init__()
        self.client = client
        self.update_ui_callback = update_ui_callback
        self.running = True

        pygame.init()
        pygame.joystick.init()
        self.joystick = pygame.joystick.Joystick(0)
        self.joystick.init()

    def apply_deadzone(self, value, threshold=0.1):
        return value if abs(value) > threshold else 0.0

    def run(self):
        while self.running:
            pygame.event.pump()
            raw_steering = self.joystick.get_axis(0)
            raw_throttle = -self.joystick.get_axis(1)
            steering = self.apply_deadzone(raw_steering)
            throttle = self.apply_deadzone(raw_throttle)

            msg = DriveCommand(steering_angle=steering, speed=throttle)
            self.client.send(msg)

            self.update_ui_callback(steering, throttle)
            time.sleep(0.05)

    def stop(self):
        self.running = False
        pygame.quit()

class ControllerApp(App):
    def build(self):
        self.label = Label(text="Starting controller...")
        self.client = CanBusClient()
        self.thread = ControllerThread(self.client, self.update_ui)
        self.thread.start()
        return self.label

    def update_ui(self, steering, throttle):
        self.label.text = f"Steering: {steering:.2f}, Throttle: {throttle:.2f}"

    def on_stop(self):
        self.thread.stop()

if __name__ == '__main__':
    ControllerApp().run()
