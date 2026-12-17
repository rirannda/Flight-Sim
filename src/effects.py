from ursina import Audio, Entity, Vec3, clamp, color, destroy, distance, invoke

sound_speed: float = 340.0  # m/s
max_sound_distance: float = 3000.0  # m/s
max_volume: float = 0.8
explosion_sound = "assets/sounds/test.wav"


def spawn_explosion_visual(position, scale=1.0):
    flash = Entity(
        model="sphere", color=color.orange, scale=Vec3(0.3, 0.3, 0.3), position=position
    )
    flash.animate_scale(18 * scale, 0.2)
    flash.fade_out(duration=0.2)
    destroy(flash, delay=0.4)
    smoke = Entity(
        model="sphere",
        color=color.dark_gray,
        scale=Vec3(0.6, 0.6, 0.6),
        position=position,
    )
    smoke.animate_scale(35 * scale, 1.4)
    smoke.fade_out(duration=1.4)
    destroy(smoke, delay=2.8)


def spawn_explosion(position, listener_pos, scale=1.0):
    spawn_explosion_visual(position, scale)
    dist = distance(listener_pos, position)
    delay_time = dist / sound_speed
    decay_scale = clamp(1.0 - (dist / max_sound_distance), 0.0, 1.0)
    volume = max_volume * (decay_scale**2)
    if volume < 0.01:
        return
    if delay_time < 0.05:
        Audio(explosion_sound, volume=volume)
    else:
        invoke(Audio, explosion_sound, volume=volume, delay=delay_time)
    return
