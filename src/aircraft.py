from ursina import Entity, Vec3, clamp, color, lerp, lerp_exponential_decay


class Aircraft(Entity):
    pitch_rate = 80  # 角度
    roll_rate = 140
    yaw_rate = 35
    min_speed: float = 80.0  # m/s
    max_speed: float = 300.0
    throttle_rate: float = 0.5
    accel_rate: float = 1.5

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
        self.speed = 50.0  # m/s

    def step(self, ctrl, dt):
        self.throttle = clamp(
            self.throttle + ctrl.throttle_delta * self.throttle_rate * dt, 0.0, 1.0
        )
        target_speed = lerp(self.min_speed, self.max_speed, self.throttle)
        self.speed = lerp_exponential_decay(
            self.speed, target_speed, dt, self.accel_rate
        )
        self.rotate(
            Vec3(
                ctrl.pitch * self.pitch_rate * dt,
                ctrl.yaw * self.yaw_rate * dt,
                ctrl.roll * self.roll_rate * dt,
            )
        )
        self.position = self.position + (self.forward * self.speed * dt)
