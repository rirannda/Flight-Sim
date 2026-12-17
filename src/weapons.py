class Weapon:
    def __init__(self, name="Test-Weapon", max_ammo=None, cooldown=1):
        self.name = name
        # test Weapon
        self.max_ammo = max_ammo
        self.ammo = self.max_ammo
        self.cooldown = cooldown  # s
        self.cooldown_timer = 0.0  # default
        self.model_path = None
        self.texture_path = None

    def update(self, dt):
        if self.cooldown_timer > 0:
            self.cooldown_timer -= dt
        self.cooldown_timer = max(self.cooldown_timer, 0)

    def can_fire(self) -> bool:
        return self.cooldown_timer <= 0 and ((self.ammo is None) or self.ammo > 0)

    def fire(self, owner) -> bool:  # ownerはミサイル用、未実装
        if not self.can_fire():
            return False
        self.cooldown_timer = self.cooldown
        if self.ammo is not None:
            self.ammo -= 1
        return True

    def reset(self):
        self.ammo = self.max_ammo
        self.cooldown_timer = 0.0


class DummyWeapon(Weapon):
    def __init__(self):
        super().__init__()

    def fire(self, owner) -> bool:
        if super().fire(owner):
            print(f"Fired {self.name} .")
            return True
        return False
