from dataclasses import dataclass

from ursina import Color, color


@dataclass(frozen=True)
class AircraftSpec:
    name: str = "TEST-1"
    # 仮モデル用
    body_color: Color = color.light_gray
    wings_color: Color = color.blue
    tail_color: Color = color.green
    model_path: str | None = None
    texture_path: str | None = None
    pitch_rate: float = 80  # 角度
    roll_rate: float = 140
    yaw_rate: float = 35
    min_speed: float = 70.0  # m/s
    cruise_speed: float = 200
    min_flight_speed: float = 30.0
    max_speed: float = 500.0
    initial_throttle: float = 0.3
    throttle_rate: float = 0.5
    accel_rate: float = 1.5
    gravity_accel: float = 30.0
    stall_speed: float = 95.0
    stall_gravity: float = 40.0
    stall_pitch_rate: float = 40
    velocity_align_rate: float = 3.0
    high_g_turn_multiplier: float = 1.0
    high_g_decel_rate: float = 1.0
    can_psm: bool = False
    max_hp: int = 5000


# ハイGターンしない時は失速しないように色々値を調整すべき

# balance
SPEC_T1 = AircraftSpec(
    name="T-1",  # test-1
    body_color=color.light_gray,
    wings_color=color.blue,
    tail_color=color.green,
    can_psm=True,
)

# speed
SPEC_T2 = AircraftSpec(
    name="T-2",  # test-2
    body_color=color.blue,
    wings_color=color.red,
    tail_color=color.pink,
    pitch_rate=60,  # 角度
    roll_rate=90,
    yaw_rate=20,
    min_speed=90.0,  # m/s
    cruise_speed=200,
    min_flight_speed=30.0,
    max_speed=700.0,
    accel_rate=1.8,
    stall_speed=115.0,
    stall_pitch_rate=50,
    velocity_align_rate=4.0,
    can_psm=False,
    max_hp=2500,
)
