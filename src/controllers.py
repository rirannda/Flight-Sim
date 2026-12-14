from dataclasses import dataclass

from ursina import held_keys


@dataclass
class ControlInput:
    pitch: float = 0.0
    roll: float = 0.0
    yaw: float = 0.0
    throttle_delta: float = 0.0
    fire: bool = False
    eject: bool = False


class KeyboardController:
    invert_pitch: bool = False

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
