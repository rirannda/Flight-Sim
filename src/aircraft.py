import math

from ursina import (
    Entity,
    Vec3,
    boxcast,
    clamp,
    color,
    lerp,
    lerp_exponential_decay,
    slerp,
)


class Aircraft(Entity):
    pitch_rate = 80  # 角度
    stall_pitch_rate = 40
    roll_rate = 140
    yaw_rate = 35
    min_speed: float = 80.0  # m/s
    max_speed: float = 300.0
    throttle_rate: float = 0.5
    accel_rate: float = 1.5
    gravity_accel: float = 30.0
    stall_speed: float = 95.0
    stall_gravity: float = 40.0
    min_flight_speed: float = 30.0
    warn_boundary = 4500.0
    turn_boundary = 4850.0
    hard_boundary = 4980.0

    def __init__(self, **kwargs):
        super().__init__(scale=Vec3(1, 1, 1), **kwargs)
        Entity(
            model="cube",
            parent=self,
            scale=Vec3(1, 1, 4),
            position=Vec3(0, 0, 0),
            color=color.light_gray,
        )  # 胴体
        Entity(
            model="cube",
            parent=self,
            scale=Vec3(5, 0.2, 1.2),
            position=Vec3(0, 0, 0),
            color=color.blue,
        )  # 主翼
        Entity(
            model="cube",
            parent=self,
            scale=Vec3(0.3, 1.5, 1.5),
            position=Vec3(0, 1, -1.5),
            color=color.green,
        )  # 尾翼
        Entity(
            model="cube",
            parent=self,
            scale=Vec3(0.2, 0.2, 0.2),
            position=Vec3(0, 0, 2),
            color=color.pink,
        )  # 機首マーカー
        self.throttle = 0.35
        self.speed = 150.0  # m/s
        self.spawn_position: Vec3 = Vec3(self.position)
        self.crashed: bool = False
        self.is_stalling: bool = False
        self.out_of_bounds = False
        self.auto_returning = False
        self._turn_target = Entity(enabled=False, add_to_scene_entities=False)

    def step(self, ctrl, dt):
        if self.crashed:
            return

        edge_dist = max(abs(self.x), abs(self.z))
        self.out_of_bounds = edge_dist > self.warn_boundary
        self.auto_returning = edge_dist > self.turn_boundary

        self.throttle = clamp(
            self.throttle + ctrl.throttle_delta * self.throttle_rate * dt, 0.0, 1.0
        )

        target_speed = lerp(self.min_speed, self.max_speed, self.throttle)

        self.speed = lerp_exponential_decay(
            self.speed, target_speed, dt, self.accel_rate
        )
        self.speed -= self.forward.y * self.gravity_accel * dt
        self.speed = clamp(self.speed, self.min_flight_speed, self.max_speed * 1.2)

        if self.auto_returning:
            yaw = math.degrees(math.atan2(-self.x, -self.z))
            self._turn_target.rotation = Vec3(0, yaw, 0)
            self.quaternion = slerp(
                self.quaternion, self._turn_target.quaternion, 1.0 - math.exp(-3.0 * dt)
            )
        else:
            self.rotate(
                Vec3(
                    ctrl.pitch * self.pitch_rate * dt,
                    ctrl.yaw * self.yaw_rate * dt,
                    ctrl.roll * self.roll_rate * dt,
                )
            )

        fall_y = 0.0
        if self.speed < self.stall_speed:
            self.is_stalling = True
            stall_ratio = clamp(
                (self.stall_speed - self.speed) / self.stall_speed, 0.0, 1.0
            )
            fall_y = self.stall_gravity * stall_ratio * dt
            if self.forward.y > -0.85:
                sign = 1.0 if self.up.y >= 0 else -1.0
                self.rotate(Vec3(sign * self.stall_pitch_rate * stall_ratio * dt, 0, 0))
        else:
            self.is_stalling = False

        prev_pos = Vec3(self.position)
        next_pos = prev_pos + self.forward * self.speed * dt + Vec3(0, -fall_y, 0)
        next_pos.x = clamp(next_pos.x, -self.hard_boundary, self.hard_boundary)
        next_pos.z = clamp(next_pos.z, -self.hard_boundary, self.hard_boundary)
        move_vec = next_pos - prev_pos
        move_dist = move_vec.length()
        if move_dist > 0:
            hit = boxcast(
                origin=prev_pos,
                direction=move_vec.normalized(),
                distance=move_dist,
                thickness=(3.0, 1.2),
                ignore=[self, *self.children],
            )
            if hit.hit or next_pos.y <= -50:
                self.crashed = True
                self.speed = 0.0
                self.visible = False
                self.is_stalling = False
                if hit.hit:
                    self.position = hit.world_point
                return
        self.position = next_pos

    def reset(self):
        self.position = Vec3(self.spawn_position)
        self.rotation = Vec3(0, 0, 0)
        self.throttle = 0.35
        self.speed = 150.0
        self.crashed = False
        self.is_stalling = False
        self.visible = True
        self.out_of_bounds = False
        self.auto_returning = False
