import os

os.environ["XMODIFIERS"] = "@im=none"

import math
from pathlib import Path

from ursina import (
    Circle,
    Entity,
    Text,
    Ursina,
    Vec3,
    application,
    camera,
    color,
    lerp,
    lerp_exponential_decay,
    slerp,
    time,
    window,
)

from aircraft import Aircraft
from controllers import ControlInput, KeyboardController, MouseVirtualStickController
from effects import spawn_explosion
from specs import SPEC_T1, SPEC_T2, AircraftSpec

application.asset_folder = Path(__file__).resolve().parent.parent

app = Ursina(borderless=False)
window.title = "flight-sim"
window.fps_counter.enabled = True
window.color = color.azure
camera.fov = 65

base = Entity(
    model="cube",
    scale=Vec3(10000, 1, 10000),
    position=Vec3(0, 0, 0),
    texture="white_cube",
    texture_scale=(300, 300),
    color=color.dark_gray,
    collider="box",
)

box1 = Entity(
    model="cube",
    scale=Vec3(20, 20, 20),
    color=color.gray,
    position=Vec3(100, 500, 100),
    collider="box",
)
box2 = Entity(
    model="cube",
    scale=Vec3(20, 20, 20),
    color=color.gray,
    position=Vec3(-50, 500, 100),
    collider="box",
)
box3 = Entity(
    model="cube",
    scale=Vec3(20, 20, 20),
    color=color.gray,
    position=Vec3(100, 500, 0),
    collider="box",
)
box4 = Entity(
    model="cube",
    scale=Vec3(20, 20, 20),
    color=color.gray,
    position=Vec3(200, 700, 200),
    collider="box",
)
box5 = Entity(
    model="cube",
    scale=Vec3(20, 20, 20),
    color=color.gray,
    position=Vec3(0, 700, 200),
    collider="box",
)
box6 = Entity(
    model="cube",
    scale=Vec3(20, 20, 20),
    color=color.gray,
    position=Vec3(200, 700, 0),
    collider="box",
)

tower1 = Entity(
    model="cube",
    scale=Vec3(10, 1000, 10),
    color=color.gray,
    position=Vec3(150, 0, 0),
    collider="box",
)
tower2 = Entity(
    model="cube",
    scale=Vec3(10, 1000, 10),
    color=color.gray,
    position=Vec3(-50, 0, 150),
    collider="box",
)

keyboard_ctrl = KeyboardController()
mouse_ctrl = MouseVirtualStickController()
# test_ctrl = ControlInput()  # for test
# test_aircraft = Aircraft(SPEC_T2, position=Vec3(0, 500, 3000))  # for test
use_mouse = False
active_ctrl = keyboard_ctrl
player_aircraft = Aircraft(SPEC_T1, position=Vec3(0, 500, 0))  # 本番は機体は変数
aircrafts: list = []
aircrafts.append(player_aircraft)
aircrafts_controllers: dict = {player_aircraft: active_ctrl}  # aircraft:controller
camera_target = player_aircraft
camera.position = Vec3(0, 500, -20)
speed_text = Text(
    text="",
    position=(window.top_left.x + 0.02, window.top_left.y - 0.02),
    scale=1.5,
)
stall_text = Text(
    text="STALL!",
    origin=(0, 0),
    position=(0, 0.38),
    scale=1.5,
    color=color.red,
    enabled=False,
)
crash_text = Text(
    text="CRASHED!\nPress R or Backspace to Respawn",
    origin=(0, 0),
    scale=2,
    color=color.red,
    enabled=False,
)
boundary_text = Text(
    text="RETURN TO COMBAT AREA",
    origin=(0, 0.5),
    position=(0, 0.30),
    scale=1.5,
    color=color.orange,
    enabled=False,
)


stick_ui = Entity(parent=camera.ui, enabled=False)
guide_circle = Entity(
    parent=stick_ui,
    model=Circle(
        resolution=48,
        radius=mouse_ctrl.max_radius,
        mode="line",
        thickness=2,
    ),
    color=color.white50,
)
deadzone_circle = Entity(
    parent=stick_ui,
    model=Circle(
        resolution=48,
        radius=mouse_ctrl.deadzone,
        mode="line",
        thickness=2,
    ),
    color=color.white50,
)
stick_dot = Entity(parent=stick_ui, model="circle", scale=Vec3(0.015), color=color.lime)


def input(key):
    global use_mouse, active_ctrl
    if key == "m":
        use_mouse = not use_mouse
        active_ctrl = mouse_ctrl if use_mouse else keyboard_ctrl
        aircrafts_controllers[player_aircraft] = active_ctrl
        stick_ui.enabled = use_mouse
    if key == "backspace":
        respawn(player_aircraft)
    if key == "r" and player_aircraft.crashed:
        respawn(player_aircraft)
    # for sound delay and decay test
    if key == "1":
        spawn_explosion(
            player_aircraft.position + Vec3(0, 0, 150), player_aircraft.position, 1
        )
    if key == "2":
        spawn_explosion(
            player_aircraft.position + Vec3(0, 0, 1000), player_aircraft.position, 1
        )


def update_camera(target, dt):
    target_cam_pos = target.position - 20 * target.forward + 5 * target.up
    camera.position = lerp_exponential_decay(camera.position, target_cam_pos, dt, 10)
    camera.quaternion = slerp(
        camera.quaternion, target.quaternion, 1 - math.exp(-8.0 * dt)
    )


def respawn(target):
    target.reset()
    if target == camera_target:
        camera.position = target.position - 20 * target.forward + 5 * target.up
        camera.quaternion = target.quaternion


def update():
    dt = min(time.dt, 0.05)
    for aircraft in aircrafts:
        controller = aircrafts_controllers[aircraft]
        ctrl = controller.read()
        was_crashed = aircraft.crashed
        aircraft.step(ctrl, dt)
        if (aircraft.crashed is not was_crashed) and (was_crashed is False):
            spawn_explosion(aircraft.position, camera.position, 1)

    if use_mouse:
        stick_dot.position = mouse_ctrl.stick_pos
    # HUDは後で見やすく、それっぽく修正
    speed_text.text = f"SPD: {player_aircraft.speed:.0f} m/s \nALT: {player_aircraft.y:.0f} \nTRL: {player_aircraft.throttle * 100:.0f} \nMODE: {'MOUSE' if use_mouse else 'KEYBOARD'}"
    stall_text.enabled = player_aircraft.is_stalling
    crash_text.enabled = player_aircraft.crashed
    boundary_text.enabled = (
        player_aircraft.out_of_bounds and not player_aircraft.crashed
    )
    if player_aircraft.auto_returning:
        boundary_text.text = "AUTO RETURNING..."
    else:
        boundary_text.text = "RETURN TO COMBAT AREA"
    update_camera(camera_target, dt)


app.run()

# ボタンはなしたら標準速度に戻す処理をあとで追加
# 墜落時は即時カメラを少し離して爆発が見えるように
