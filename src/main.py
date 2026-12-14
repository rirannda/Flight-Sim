import os

os.environ["XMODIFIERS"] = "@im=none"

import math

from ursina import (
    Entity,
    Text,
    Ursina,
    Vec3,
    camera,
    color,
    lerp,
    lerp_exponential_decay,
    slerp,
    time,
    window,
)

from aircraft import Aircraft
from controllers import KeyboardController

app = Ursina(borderless=False)
window.title = "flight-sim"
window.fps_counter.enabled = True
window.color = color.azure
camera.fov = 65

base = Entity(
    model="cube",
    scale=Vec3(6000, 1, 6000),
    position=Vec3(0, 0, 0),
    texture="white_cube",
    texture_scale=(300, 300),
    color=color.dark_gray,
)

box1 = Entity(
    model="cube", scale=Vec3(20, 20, 20), color=color.red, position=Vec3(100, 500, 100)
)
box2 = Entity(
    model="cube", scale=Vec3(20, 20, 20), color=color.red, position=Vec3(0, 500, 100)
)
box3 = Entity(
    model="cube", scale=Vec3(20, 20, 20), color=color.red, position=Vec3(100, 500, 0)
)
box4 = Entity(
    model="cube", scale=Vec3(20, 20, 20), color=color.red, position=Vec3(200, 700, 200)
)
box5 = Entity(
    model="cube", scale=Vec3(20, 20, 20), color=color.red, position=Vec3(0, 700, 200)
)
box6 = Entity(
    model="cube", scale=Vec3(20, 20, 20), color=color.red, position=Vec3(200, 700, 0)
)

tower1 = Entity(
    model="cube", scale=Vec3(5, 1000, 5), color=color.red, position=Vec3(50, 0, 0)
)
tower2 = Entity(
    model="cube", scale=Vec3(5, 1000, 5), color=color.red, position=Vec3(0, 0, 50)
)

keyctrl = KeyboardController()
aircraft = Aircraft(position=Vec3(0, 500, 0))
camera.position = Vec3(0, 500, -20)
speed_text = Text(
    text="",
    position=(window.top_left.x + 0.02, window.top_left.y - 0.02),
    scale=1.5,
)


def update_camera(dt):
    target_cam_pos = aircraft.position - 20 * aircraft.forward + 5 * aircraft.up
    camera.position = lerp_exponential_decay(camera.position, target_cam_pos, dt, 10)
    camera.quaternion = slerp(
        camera.quaternion, aircraft.quaternion, 1 - math.exp(-8.0 * dt)
    )


def update():
    dt = min(time.dt, 0.05)
    ctrl = keyctrl.read()
    aircraft.step(ctrl, dt)
    speed_text.text = f"SPD: {aircraft.speed:.0f} m/s"  # ボタンはなしたら標準速度に戻す処理をあとで追加
    update_camera(dt)


app.run()
