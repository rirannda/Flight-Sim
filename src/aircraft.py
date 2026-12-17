import math

from ursina import (
    Color,
    Entity,
    Vec3,
    boxcast,
    clamp,
    color,
    lerp,
    lerp_exponential_decay,
    slerp,
)


# 性能値は機体ごとに変えれると良い
class Aircraft(Entity):
    warn_boundary = 4500.0  # 拡張必須
    turn_boundary = 4850.0
    hard_boundary = 4980.0

    @property
    def speed(self) -> float:
        return self.velocity.length()

    @property
    def current_weapon(self):
        if len(self.weapons) == 0:
            return None
        return self.weapons[self.selected_weapon_index]

    def __init__(self, spec, weapons=None, **kwargs):
        self.spec = spec
        super().__init__(scale=Vec3(1, 1, 1), **kwargs)
        Entity(
            model="cube",
            parent=self,
            scale=Vec3(1, 1, 4),
            position=Vec3(0, 0, 0),
            color=self.spec.body_color,
        )  # 胴体
        Entity(
            model="cube",
            parent=self,
            scale=Vec3(5, 0.2, 1.2),
            position=Vec3(0, 0, 0),
            color=self.spec.wings_color,
        )  # 主翼
        Entity(
            model="cube",
            parent=self,
            scale=Vec3(0.3, 1.5, 1.5),
            position=Vec3(0, 1, -1.5),
            color=self.spec.tail_color,
        )  # 尾翼
        Entity(
            model="cube",
            parent=self,
            scale=Vec3(0.2, 0.2, 0.2),
            position=Vec3(0, 0, 2),
            color=color.pink,
        )  # 機首マーカー
        if weapons is None:
            weapons = []
        else:
            weapons = list(weapons)
        self.weapons = weapons
        self.selected_weapon_index = 0
        self.hp = self.spec.max_hp
        self.throttle = self.spec.initial_throttle
        self.velocity = self.forward * self.spec.cruise_speed  # m/s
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
            self.throttle + ctrl.throttle_delta * self.spec.throttle_rate * dt, 0.0, 1.0
        )

        target_speed = lerp(self.spec.min_speed, self.spec.max_speed, self.throttle)

        aircraft_speed = lerp_exponential_decay(
            self.speed, target_speed, dt, self.spec.accel_rate
        )
        aircraft_speed -= self.forward.y * self.spec.gravity_accel * dt
        aircraft_speed = clamp(
            aircraft_speed, self.spec.min_flight_speed, self.spec.max_speed * 1.2
        )

        if self.auto_returning:
            yaw = math.degrees(math.atan2(-self.x, -self.z))
            self._turn_target.rotation = Vec3(0, yaw, 0)
            self.quaternion = slerp(
                self.quaternion, self._turn_target.quaternion, 1.0 - math.exp(-3.0 * dt)
            )
        else:
            self.rotate(
                Vec3(
                    ctrl.pitch * self.spec.pitch_rate * dt,
                    ctrl.yaw * self.spec.yaw_rate * dt,
                    ctrl.roll * self.spec.roll_rate * dt,
                )
            )

        target_velocity = self.forward * aircraft_speed
        self.velocity = lerp_exponential_decay(
            self.velocity, target_velocity, dt, self.spec.velocity_align_rate
        )

        fall_y = 0.0
        if self.speed < self.spec.stall_speed:
            self.is_stalling = True
            stall_ratio = clamp(
                (self.spec.stall_speed - self.speed) / self.spec.stall_speed, 0.0, 1.0
            )
            fall_y = self.spec.stall_gravity * stall_ratio * dt
            if self.forward.y > -0.85:
                sign = 1.0 if self.up.y >= 0 else -1.0
                self.rotate(
                    Vec3(sign * self.spec.stall_pitch_rate * stall_ratio * dt, 0, 0)
                )
        else:
            self.is_stalling = False

        prev_pos = Vec3(self.position)
        next_pos = prev_pos + self.velocity * dt + Vec3(0, -fall_y, 0)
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
                self.velocity = Vec3(0, 0, 0)
                self.visible = False
                self.is_stalling = False
                if hit.hit:
                    self.position = hit.world_point
                return
        self.position = next_pos
        for weapon in self.weapons:
            weapon.update(dt)
        if ctrl.switch_weapon:
            self.switch_weapon()
        if ctrl.fire and self.current_weapon is not None:
            self.current_weapon.fire(self)

    def reset(self):
        self.position = Vec3(self.spawn_position)
        self.rotation = Vec3(0, 0, 0)
        self.throttle = self.spec.initial_throttle
        self.velocity = self.forward * self.spec.cruise_speed
        self.hp = self.spec.max_hp
        self.crashed = False
        self.is_stalling = False
        self.visible = True
        self.out_of_bounds = False
        self.auto_returning = False
        for weapon in self.weapons:
            weapon.reset()
        self.selected_weapon_index = 0

    def switch_weapon(self):
        if len(self.weapons) > 1:
            self.selected_weapon_index = (self.selected_weapon_index + 1) % len(
                self.weapons
            )
