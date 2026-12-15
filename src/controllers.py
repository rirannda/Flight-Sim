import math
from dataclasses import dataclass

from ursina import Vec2, clamp, held_keys, mouse


@dataclass
class ControlInput:
    pitch: float = 0.0
    roll: float = 0.0
    yaw: float = 0.0
    throttle_delta: float = 0.0
    fire: bool = False
    eject: bool = False
    high_g: bool = False
    switch_weapon: bool = False


class KeyboardController:
    def __init__(self):
        self.invert_pitch: bool = False

    def read(self):
        td = 0.0
        r = 0.0
        y = 0.0
        p = 0.0
        if held_keys["left shift"]:
            td += 1.0  # throttle_delta
        if held_keys["left control"]:
            td -= 1.0
        if held_keys["a"]:
            r -= 1.0  # roll
        if held_keys["d"]:
            r += 1.0
        if held_keys["q"]:
            y -= 1.0  # yaw
        if held_keys["e"]:
            y += 1.0
        if held_keys["w"]:
            p += 1.0  # pitch-up
        if held_keys["s"]:
            p -= 1.0  # pitch-down
        if self.invert_pitch:
            p = -p
        return ControlInput(pitch=p, roll=r, yaw=y, throttle_delta=td)


class MouseVirtualStickController:
    def __init__(self):
        self.max_radius: float = 0.25
        self.deadzone: float = 0.03
        self.invert_pitch: bool = True
        self.stick_pos: Vec2 = Vec2(0.0, 0.0)

    def read(self):
        mx, my = mouse.x, mouse.y
        td = 0.0
        r = 0.0
        y = 0.0
        p = 0.0

        dist = math.hypot(mx, my)
        strength = clamp(
            (dist - self.deadzone) / (self.max_radius - self.deadzone), 0.0, 1.0
        )

        if dist <= self.deadzone:
            p = 0.0
            r = 0.0
            self.stick_pos = Vec2(mx, my)
        else:
            dir_x = mx / dist
            dir_y = my / dist
            r = dir_x * strength
            p = dir_y * strength
            clamped_dist = min(dist, self.max_radius)
            self.stick_pos = Vec2(dir_x * clamped_dist, dir_y * clamped_dist)
        if held_keys["q"]:
            y -= 1.0  # yaw
        if held_keys["e"]:
            y += 1.0
        if held_keys["left shift"]:
            td += 1.0  # throttle_delta
        if held_keys["left control"]:
            td -= 1.0
        if self.invert_pitch:
            p = -p
        return ControlInput(pitch=p, roll=r, yaw=y, throttle_delta=td)


# ACEみたいな照準ベースのモードも欲しい
