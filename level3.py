import pygame
from settings import *
import random
import math
import array


# ==========================================
# Audio Engine: Generate "Jingle Bells" Notes in Code
# ==========================================
def create_jingle_bells_sounds():
    C, D, E, F, G = 261.6, 293.7, 329.6, 349.2, 392.0
    notes = [
        E, E, E,
        E, E, E,
        E, G, C, D, E,
        F, F, F, F,
        F, E, E, E, E,
        D, D, E, D,
        G
    ]
    sounds = []
    sample_rate = 44100
    for freq in notes:
        duration = 0.25
        volume = 0.4
        n_samples = int(sample_rate * duration)
        buf = array.array('h')
        for i in range(n_samples):
            t = float(i) / sample_rate
            envelope = 1.0 - (i / n_samples)
            val = int(volume * envelope * 32767.0 * math.sin(2.0 * math.pi * freq * t))
            buf.append(val)
            buf.append(val)
        sounds.append(pygame.mixer.Sound(buffer=buf))
    return sounds


# ==========================================
# Level 3: Castle Room
# ==========================================
class Level3:
    def __init__(self, current_hp):
        self.hp = current_hp
        self.max_hp = 5
        self.invincible_timer = -9999
        self.invincible_duration = 1500
        self.failed_screen_timer = None
        self.level_complete_timer = None
        self.fade_alpha = 0
        self.fade_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        self.failed_font = pygame.font.SysFont("Arial", 60, bold=True)
        self.vel_y = 0
        self.gravity = 0.8
        self.jump_power = -18
        self.state = "intro"
        self.ground_y = GAME_HEIGHT - 60

        self.bg_img = pygame.image.load("ISE ASSETS/background/castleInside.png").convert()
        self.bg_img = pygame.transform.scale(self.bg_img, (GAME_WIDTH, GAME_HEIGHT))
        self.guardrail_img = pygame.image.load("ISE ASSETS/assets/guardrail.png").convert_alpha()
        self.guardrail_img = pygame.transform.scale(self.guardrail_img, (GAME_WIDTH, GAME_HEIGHT))

        violin_raw = pygame.image.load("ISE ASSETS/assets/violin.png").convert()
        color_key = violin_raw.get_at((0, 0))
        violin_raw.set_colorkey(color_key)
        orig_w, orig_h = violin_raw.get_size()
        target_w = 150
        ratio = target_w / orig_w
        self.violin_img = pygame.transform.scale(violin_raw, (target_w, int(orig_h * ratio)))
        self.violin_rect = self.violin_img.get_rect(midbottom=(GAME_WIDTH // 2, self.ground_y + 10))
        self.has_violin = False

        heart_img = pygame.image.load("ISE ASSETS/assets/heart01.png").convert_alpha()
        self.heart_img = pygame.transform.scale(heart_img, (40, 40))
        heart_empty_img = pygame.image.load("ISE ASSETS/assets/heart02.png").convert_alpha()
        self.heart_empty_img = pygame.transform.scale(heart_empty_img, (40, 40))

        santa_w, santa_h = 70, 100

        def load_frames(paths, target_w, target_h):
            frames = []
            for p in paths:
                img = pygame.image.load(p).convert()
                img.set_colorkey((0, 0, 0))
                orig_w, orig_h = img.get_size()
                ratio = min(target_w / orig_w, target_h / orig_h)
                new_w = int(orig_w * ratio)
                new_h = int(orig_h * ratio)
                img = pygame.transform.scale(img, (new_w, new_h))
                canvas = pygame.Surface((target_w, target_h), pygame.SRCALPHA)
                canvas.blit(img, ((target_w - new_w) // 2, target_h - new_h))
                frames.append(canvas)
            return frames

        base = "ISE ASSETS/sprite/santaSprite/"
        self.anim_walk_r = load_frames([
            base + "walk01.png", base + "walk02.png", base + "walk03.png",
            base + "walk04.png", base + "walk05.png", base + "walk06.png"
        ], santa_w, santa_h)
        self.anim_walk_l = [pygame.transform.flip(img, True, False) for img in self.anim_walk_r]

        self.anim_jump_r = load_frames([
            base + "jump01.png", base + "jump02.png", base + "jump03.png",
            base + "jump04.png", base + "jump05.png"
        ], santa_w, santa_h)
        self.anim_jump_l = [pygame.transform.flip(img, True, False) for img in self.anim_jump_r]

        # Failed sprite uses a larger canvas to preserve its wider proportions
        self.anim_failed_r = load_frames([
            base + "failed01.png", base + "failed02.png",
            base + "failed03.png", base + "failed04.png"
        ], int(santa_w * 2.0), int(santa_h * 1.3))
        self.anim_failed_l = [pygame.transform.flip(img, True, False) for img in self.anim_failed_r]

        self.santa_dir = "right"
        self.santa_frame = 0
        self.jump_frame = 0
        self.failed_frame = 0
        self.santa_image = self.anim_walk_r[0]

        self.left_wall_x = 80
        self.right_wall_x = GAME_WIDTH - 80
        self.hitbox = pygame.Rect(0, 0, santa_w, santa_h)
        self.hitbox.midbottom = (self.left_wall_x + (santa_w // 2), self.ground_y)

        self.last_anim_update = pygame.time.get_ticks()
        self.anim_speed = 220

        self.dialogue_active = False
        self.dialogue_text = "Santa: 'A violin... Are you sure you want to take it?'"
        self.dialogue_font = pygame.font.SysFont("Arial", 24, bold=True)

        pygame.mixer.music.stop()
        self.jump_sfx = pygame.mixer.Sound("ISE ASSETS/music/jump.wav")
        self.error_sfx = pygame.mixer.Sound("ISE ASSETS/music/error.wav")
        self.fail_sfx = pygame.mixer.Sound("ISE ASSETS/music/failed.wav")
        self.step_sfx = pygame.mixer.Sound("ISE ASSETS/music/step.mp3")
        self.take_sfx = pygame.mixer.Sound("ISE ASSETS/music/take.wav")
        self.is_stepping = False
        self.jump_sfx.set_volume(0.2)
        self.error_sfx.set_volume(0.7)
        self.fail_sfx.set_volume(0.8)
        self.step_sfx.set_volume(0.6)
        self.take_sfx.set_volume(0.8)

    def update(self, events):
        keys = pygame.key.get_pressed()
        current_time = pygame.time.get_ticks()
        is_walking_input = False
        currently_walking = False

        if self.state == "intro":
            self.hitbox.x += 3
            is_walking_input = True
            currently_walking = True
            self.santa_dir = "right"
            if self.hitbox.centerx >= 200:
                self.state = "walk"

        elif self.state == "walk" or self.state == "jump":
            if keys[pygame.K_RIGHT]:
                is_walking_input = True
                if self.state == "walk":
                    currently_walking = True
                self.santa_dir = "right"
                if self.hitbox.right < self.right_wall_x:
                    self.hitbox.x += 5
            elif keys[pygame.K_LEFT]:
                is_walking_input = True
                if self.state == "walk":
                    currently_walking = True
                self.santa_dir = "left"
                if self.hitbox.left > self.left_wall_x:
                    self.hitbox.x -= 5

            if self.state == "walk" and keys[pygame.K_SPACE]:
                self.state = "jump"
                self.jump_frame = 0
                self.vel_y = self.jump_power
                self.jump_sfx.play()
                currently_walking = False

            if not self.has_violin and self.hitbox.colliderect(self.violin_rect):
                for event in events:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_UP:
                        self.dialogue_active = True
                        self.state = "dialogue"
                        self.vel_y = 0
                        break

        elif self.state == "dialogue":
            currently_walking = False
            for event in events:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_UP:
                    self.has_violin = True
                    self.dialogue_active = False
                    self.take_sfx.play()
                    self.level_complete_timer = current_time
                    self.state = "fade_out"

        if self.state not in ["dialogue", "fade_out"]:
            self.vel_y += self.gravity
            self.hitbox.y += self.vel_y
            if self.hitbox.bottom >= self.ground_y:
                self.hitbox.bottom = self.ground_y
                self.vel_y = 0
                if self.state == "jump":
                    self.state = "walk"

        if self.state in ["dialogue", "fade_out"]:
            currently_walking = False

        if currently_walking and not self.is_stepping:
            self.step_sfx.play(-1)
            self.is_stepping = True
        elif not currently_walking and self.is_stepping:
            self.step_sfx.stop()
            self.is_stepping = False

        if current_time - self.last_anim_update > self.anim_speed:
            self.last_anim_update = current_time
            if self.state == "jump":
                self.jump_frame = (self.jump_frame + 1) % 5
            elif self.state == "failed":
                if self.failed_frame < 3:
                    self.failed_frame += 1
            elif self.state == "walk" or self.state == "intro":
                if is_walking_input:
                    self.santa_frame = (self.santa_frame + 1) % 6
                else:
                    self.santa_frame = 0

        if self.state == "jump":
            self.santa_image = self.anim_jump_r[self.jump_frame] if self.santa_dir == "right" else self.anim_jump_l[self.jump_frame]
        elif self.state == "failed":
            self.santa_image = self.anim_failed_r[self.failed_frame] if self.santa_dir == "right" else self.anim_failed_l[self.failed_frame]
        elif self.state in ["walk", "intro", "dialogue", "fade_out"]:
            self.santa_image = self.anim_walk_r[self.santa_frame] if self.santa_dir == "right" else self.anim_walk_l[self.santa_frame]

        if self.level_complete_timer is not None:
            elapsed = current_time - self.level_complete_timer
            self.fade_alpha = min(255, int((elapsed / 1500) * 255))
            if elapsed > 2000:
                return "level_complete"

        return None

    def draw(self, canvas):
        canvas.blit(self.bg_img, (0, 0))
        canvas.blit(self.guardrail_img, (0, 0))
        if not self.has_violin:
            canvas.blit(self.violin_img, self.violin_rect)

        img_rect = self.santa_image.get_rect(midbottom=(self.hitbox.midbottom[0], self.hitbox.midbottom[1] + 10))
        canvas.blit(self.santa_image, img_rect)

        for i in range(self.max_hp):
            x = GAME_WIDTH - (self.max_hp - i) * 50 + 10
            y = 15
            canvas.blit(self.heart_img if i < self.hp else self.heart_empty_img, (x, y))

        if self.dialogue_active:
            box_rect = pygame.Rect(40, GAME_HEIGHT - 130, GAME_WIDTH - 80, 80)
            pygame.draw.rect(canvas, (0, 0, 0), box_rect)
            pygame.draw.rect(canvas, (255, 255, 255), box_rect, 3)
            text_surface = self.dialogue_font.render(self.dialogue_text, True, (255, 255, 255))
            canvas.blit(text_surface, (box_rect.x + 30, box_rect.y + 25))

        if (self.failed_screen_timer is not None or self.level_complete_timer is not None) and self.fade_alpha > 0:
            self.fade_surface.fill((0, 0, 0, self.fade_alpha))
            canvas.blit(self.fade_surface, (0, 0))
            if self.failed_screen_timer is not None and self.fade_alpha > 100:
                text = self.failed_font.render("YOU FAILED", True, (255, 50, 50))
                text_rect = text.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2))
                canvas.blit(text, text_rect)


# ==========================================
# Player Attack: Music Note
# ==========================================
class MusicNote:
    def __init__(self, x, y, direction, img):
        self.img = img
        self.rect = self.img.get_rect(center=(x, y))
        self.speed = 15 * direction

    def update(self):
        self.rect.x += self.speed

    def draw(self, canvas):
        canvas.blit(self.img, self.rect)


# ==========================================
# Boss Skill: Falling Snowball
# ==========================================
class FallingSnowball:
    def __init__(self, x, start_y, img):
        self.img = img
        self.rect = self.img.get_rect(midbottom=(x, start_y))
        self.vel_y = random.randint(8, 15)

    def update(self):
        self.rect.y += self.vel_y

    def draw(self, canvas):
        canvas.blit(self.img, self.rect)


# ==========================================
# Final Boss: Dark Grinch (Chain Slap Edition)
# ==========================================
class DarkGrinch:
    def __init__(self, floor1_y, floor2_y):
        self.floor1_y = floor1_y
        self.floor2_y = floor2_y
        self.floor = 1

        self.animations = self._load_all_animations()
        self.state = "walk"
        self.facing = "left"
        self.frame = 0
        self.last_anim = pygame.time.get_ticks()
        self.anim_speed = 150
        self.image = self.animations["walk"]["left"][0]
        self.rect = self.image.get_rect(midbottom=(GAME_WIDTH - 150, self.floor1_y))

        self.max_hp = 15
        self.hp = 15
        self.alive = True

        self.vel_y = 0
        self.speed = 3

        self.action_timer = pygame.time.get_ticks()
        self.action_interval = 2000
        self.falling_snowballs = []
        self.has_spawned_snowballs = False
        self.invincible_timer = 0

        self.phase_thresholds = [10, 5]
        self.is_doing_ultimate = False
        self.ultimate_slaps_done = 0
        self.target_ultimate_slaps = 3

    def _load_all_animations(self):
        boss_w, boss_h = 160, 180
        anims = {}
        base = "ISE ASSETS/sprite/darkGrinchSprite/"
        actions = ["walk", "slap", "jump", "attack", "beenAttack", "disappear"]
        for action in actions:
            frames_r = []
            for i in range(1, 5):
                img = pygame.image.load(f"{base}{action}{i:02d}.png").convert()
                img.set_colorkey((0, 0, 0))
                img = pygame.transform.scale(img, (boss_w, boss_h))
                frames_r.append(img)
            frames_l = [pygame.transform.flip(img, True, False) for img in frames_r]
            anims[action] = {"right": frames_r, "left": frames_l}
        return anims

    def take_damage(self):
        current_time = pygame.time.get_ticks()
        if (self.state not in ["beenAttack", "disappear"]
                and not self.is_doing_ultimate
                and current_time - self.invincible_timer > 500):
            self.hp -= 1
            self.invincible_timer = current_time

            if self.hp <= 0:
                self.hp = 0
                self.state = "disappear"
                self.frame = 0
                self.is_doing_ultimate = False
            else:
                if self.hp in self.phase_thresholds:
                    # Phase transition — leap to upper floor for ultimate
                    self.phase_thresholds.remove(self.hp)
                    self.is_doing_ultimate = True
                    self.ultimate_slaps_done = 0
                    self.state = "jump"
                    self.frame = 0
                    self.vel_y = -35
                    self.floor = 1
                else:
                    self.state = "beenAttack"
                    self.frame = 0
                    self.action_timer = current_time

    def update(self, player_rect, snowball_img):
        current_time = pygame.time.get_ticks()

        # Animation tick
        if current_time - self.last_anim > self.anim_speed:
            self.last_anim = current_time
            self.frame += 1
            if self.frame >= 4:
                if self.state == "disappear":
                    self.alive = False
                    self.frame = 3
                elif self.state == "beenAttack":
                    self.state = "walk"
                    self.frame = 0
                    self.action_timer = current_time
                elif self.state == "attack":
                    self.state = "walk"
                    self.frame = 0
                    self.action_timer = current_time
                elif self.state == "slap":
                    if self.is_doing_ultimate:
                        self.ultimate_slaps_done += 1
                        if self.ultimate_slaps_done >= self.target_ultimate_slaps:
                            # All slaps done — jump back down to ground floor
                            self.state = "jump"
                            self.frame = 0
                            self.vel_y = -10
                            self.is_doing_ultimate = False
                        else:
                            # Keep walking on upper floor before next slap
                            self.state = "walk"
                            self.frame = 0
                            self.action_timer = current_time
                            self.action_interval = 800
                    else:
                        self.state = "walk"
                        self.frame = 0
                        self.action_timer = current_time
                else:
                    self.frame %= 4

            if self.state in self.animations and self.frame < 4:
                self.image = self.animations[self.state][self.facing][self.frame]

        if not self.alive or self.state in ["disappear", "beenAttack"]:
            self._update_snowballs()
            return

        # Face the player
        if self.state not in ["jump", "slap"]:
            self.facing = "left" if player_rect.centerx < self.rect.centerx else "right"

        if self.state == "walk":
            dir_x = -1 if self.facing == "left" else 1
            self.rect.x += self.speed * dir_x

            # Depth tracking on ground floor (pseudo-3D)
            if self.floor == 1:
                if self.rect.bottom < player_rect.bottom - 5:
                    self.rect.bottom += 2
                elif self.rect.bottom > player_rect.bottom + 5:
                    self.rect.bottom -= 2

                # Melee attack when close enough
                if (abs(self.rect.centerx - player_rect.centerx) < 120
                        and abs(self.rect.bottom - player_rect.bottom) < 30):
                    self.state = "attack"
                    self.frame = 0

            # Ultimate slap trigger on upper floor
            if self.is_doing_ultimate and self.floor == 2:
                if current_time - self.action_timer > self.action_interval:
                    self.state = "slap"
                    self.frame = 0
                    self.has_spawned_snowballs = False

            # Regular behavior decision timer
            elif not self.is_doing_ultimate and current_time - self.action_timer > self.action_interval:
                self.action_timer = current_time
                roll = random.random()
                if self.floor == 1:
                    if roll < 0.2:
                        self.state = "jump"
                        self.frame = 0
                        self.vel_y = -35
                    else:
                        self.action_interval = random.randint(1000, 2000)
                elif self.floor == 2:
                    if roll < 0.7:
                        self.state = "slap"
                        self.frame = 0
                        self.has_spawned_snowballs = False
                    else:
                        self.state = "jump"
                        self.frame = 0
                        self.vel_y = -10

        elif self.state == "jump":
            self.vel_y += 1.2
            self.rect.y += self.vel_y
            if self.vel_y > 0:
                if self.floor == 1:
                    if self.rect.bottom >= self.floor2_y:
                        # Landed on upper floor
                        self.rect.bottom = self.floor2_y
                        self.floor = 2
                        if self.is_doing_ultimate:
                            self.state = "slap"
                            self.frame = 0
                            self.has_spawned_snowballs = False
                        else:
                            self.state = "walk"
                            self.action_timer = current_time
                            self.action_interval = random.randint(1000, 2000)
                elif self.floor == 2:
                    target_floor1 = player_rect.bottom
                    if self.rect.bottom >= target_floor1:
                        # Landed back on ground floor
                        self.rect.bottom = target_floor1
                        self.floor = 1
                        self.state = "walk"
                        self.action_timer = current_time
                        self.action_interval = random.randint(1000, 2000)

        elif self.state == "slap":
            if self.frame == 2 and not getattr(self, "has_spawned_snowballs", False):
                self.has_spawned_snowballs = True
                snowball_count = random.randint(6, 9) if self.is_doing_ultimate else random.randint(3, 5)
                for _ in range(snowball_count):
                    spawn_x = random.randint(50, GAME_WIDTH - 50)
                    spawn_y = random.randint(-400, -50)
                    self.falling_snowballs.append(FallingSnowball(spawn_x, spawn_y, snowball_img))

        # Boundary clamping — lock boss within arena walls
        # Vertical (depth) clamp — prevents boss from walking into back wall
        min_y = GAME_HEIGHT - 120
        max_y = GAME_HEIGHT - 30
        if self.floor == 1:
            if self.rect.bottom < min_y:
                self.rect.bottom = min_y
            if self.rect.bottom > max_y:
                self.rect.bottom = max_y

        # Horizontal trapezoid clamp
        boss_bottom = max(min_y, min(max_y, self.rect.bottom))
        ratio = (boss_bottom - min_y) / (max_y - min_y) if max_y > min_y else 1
        front_left = 100
        front_right = GAME_WIDTH - 100
        back_left = 220
        back_right = GAME_WIDTH - 220
        boss_left_wall = back_left + ratio * (front_left - back_left)
        boss_right_wall = back_right + ratio * (front_right - back_right)
        if self.rect.centerx < boss_left_wall:
            self.rect.centerx = int(boss_left_wall)
        if self.rect.centerx > boss_right_wall:
            self.rect.centerx = int(boss_right_wall)

        self._update_snowballs()

    def _update_snowballs(self):
        for sb in self.falling_snowballs[:]:
            sb.update()
            if sb.rect.top > GAME_HEIGHT:
                self.falling_snowballs.remove(sb)


# ==========================================
# Boss Level: Final Battle
# ==========================================
class BossLevel:
    def __init__(self, current_hp):
        self.hp = current_hp
        self.max_hp = 5
        self.invincible_timer = -9999
        self.invincible_duration = 1500
        self.failed_screen_timer = None
        self.fade_alpha = 0
        self.fade_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        self.failed_font = pygame.font.SysFont("Arial", 60, bold=True)
        self.win_timer = None
        self.vel_y = 0
        self.gravity = 0.8
        self.jump_power = -18
        self.state = "walk"

        # Arena bounds — tighten the back wall so player can't walk into it
        self.santa_ground_y = GAME_HEIGHT - 80
        self.min_ground_y = GAME_HEIGHT - 120  # back wall limit
        self.max_ground_y = GAME_HEIGHT - 30
        self.floor2_y = GAME_HEIGHT // 2 - 20
        self.front_left_wall = 100
        self.front_right_wall = GAME_WIDTH - 100
        self.back_left_wall = 220
        self.back_right_wall = GAME_WIDTH - 220

        # Asset loading
        self.bg_img = pygame.image.load("ISE ASSETS/background/castleInside.png").convert()
        self.bg_img = pygame.transform.scale(self.bg_img, (GAME_WIDTH, GAME_HEIGHT))
        self.guardrail_img = pygame.image.load("ISE ASSETS/assets/guardrail.png").convert_alpha()
        self.guardrail_img = pygame.transform.scale(self.guardrail_img, (GAME_WIDTH, GAME_HEIGHT))

        heart_img = pygame.image.load("ISE ASSETS/assets/heart01.png").convert_alpha()
        self.heart_img = pygame.transform.scale(heart_img, (40, 40))
        heart_empty_img = pygame.image.load("ISE ASSETS/assets/heart02.png").convert_alpha()
        self.heart_empty_img = pygame.transform.scale(heart_empty_img, (40, 40))

        sb_raw = pygame.image.load("ISE ASSETS/assets/snowball.png").convert()
        sb_raw.set_colorkey((0, 0, 0))
        sb_raw = pygame.transform.rotate(sb_raw, 90)
        orig_w, orig_h = sb_raw.get_size()
        ratio = 40 / orig_w
        self.snowball_img = pygame.transform.scale(sb_raw, (40, int(orig_h * ratio)))

        rhythm_raw = pygame.image.load("ISE ASSETS/assets/rhythm.png").convert_alpha()
        self.rhythm_img_r = pygame.transform.scale(rhythm_raw, (40, 50))
        self.rhythm_img_l = pygame.transform.flip(self.rhythm_img_r, True, False)

        lay_raw = pygame.image.load("ISE ASSETS/sprite/grinchSprite/lay.png").convert_alpha()
        orig_w, orig_h = lay_raw.get_size()
        target_lay_w = 280
        ratio = target_lay_w / orig_w
        self.lay_img = pygame.transform.scale(lay_raw, (target_lay_w, int(orig_h * ratio)))

        santa_w, santa_h = 120, 100

        def load_frames(paths, target_w, target_h):
            frames = []
            for p in paths:
                img = pygame.image.load(p).convert()
                img.set_colorkey((0, 0, 0))
                orig_w, orig_h = img.get_size()
                ratio = min(target_w / orig_w, target_h / orig_h)
                new_w = int(orig_w * ratio)
                new_h = int(orig_h * ratio)
                img = pygame.transform.scale(img, (new_w, new_h))
                canvas = pygame.Surface((target_w, target_h), pygame.SRCALPHA)
                canvas.blit(img, ((target_w - new_w) // 2, target_h - new_h))  # bottom-aligned
                frames.append(canvas)
            return frames

        base = "ISE ASSETS/sprite/santaSprite/"
        self.anim_walk_r = load_frames([
            base + "violinWalk01.png", base + "violinWalk02.png",
            base + "violinWalk03.png", base + "violinWalk04.png"
        ], santa_w, santa_h)
        self.anim_walk_l = [pygame.transform.flip(img, True, False) for img in self.anim_walk_r]

        self.anim_jump_r = load_frames([
            base + "violinJump01.png", base + "violinJump02.png",
            base + "violinJump03.png", base + "violinJump04.png"
        ], santa_w, santa_h)
        self.anim_jump_l = [pygame.transform.flip(img, True, False) for img in self.anim_jump_r]

        # Failed sprite uses larger canvas to preserve wider proportions
        self.anim_failed_r = load_frames([
            base + "failed01.png", base + "failed02.png",
            base + "failed03.png", base + "failed04.png"
        ], int(santa_w * 1.5), int(santa_h * 1.3))
        self.anim_failed_l = [pygame.transform.flip(img, True, False) for img in self.anim_failed_r]

        self.santa_dir = "right"
        self.santa_frame = 0
        self.jump_frame = 0
        self.failed_frame = 0
        self.santa_image = self.anim_walk_r[0]

        self.hitbox = pygame.Rect(0, 0, santa_w, santa_h)
        self.hitbox.midbottom = (self.front_left_wall + 50, self.santa_ground_y)

        self.last_anim_update = pygame.time.get_ticks()
        self.anim_speed = 220
        self.music_notes = []
        self.last_shoot_time = 0

        self.boss = DarkGrinch(self.santa_ground_y, self.floor2_y)

        pygame.mixer.music.load("ISE ASSETS/music/bgm03.mp3")
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        self.jump_sfx = pygame.mixer.Sound("ISE ASSETS/music/jump.wav")
        self.error_sfx = pygame.mixer.Sound("ISE ASSETS/music/error.wav")
        self.fail_sfx = pygame.mixer.Sound("ISE ASSETS/music/failed.wav")
        self.step_sfx = pygame.mixer.Sound("ISE ASSETS/music/step.mp3")
        try:
            self.jingle_sounds = create_jingle_bells_sounds()
            self.jingle_index = 0
            self.use_jingle = True
        except Exception as e:
            print("Falling back to alternate shoot SFX:", e)
            self.shoot_sfx = pygame.mixer.Sound("ISE ASSETS/music/take.wav")
            self.use_jingle = False
        self.is_stepping = False
        self.jump_sfx.set_volume(0.2)
        self.error_sfx.set_volume(0.7)
        self.fail_sfx.set_volume(0.8)
        self.step_sfx.set_volume(0.6)

    def _take_damage(self, current_time):
        if self.state == "failed":
            return
        if current_time - self.invincible_timer > self.invincible_duration:
            self.hp -= 1
            self.invincible_timer = current_time
            if self.hp <= 0:
                self.hp = 0
                self.state = "failed"
                self.failed_frame = 0
                self.failed_screen_timer = current_time
                pygame.mixer.music.stop()
                self.fail_sfx.play()
            else:
                self.error_sfx.play()

    def update(self, events):
        keys = pygame.key.get_pressed()
        current_time = pygame.time.get_ticks()
        is_walking_input = False
        currently_walking = False

        if self.win_timer is None and self.state != "failed":
            # Calculate dynamic trapezoid walls based on current depth
            ratio = (self.santa_ground_y - self.min_ground_y) / (self.max_ground_y - self.min_ground_y)
            if self.max_ground_y == self.min_ground_y:
                ratio = 1
            current_left_wall = self.back_left_wall + ratio * (self.front_left_wall - self.back_left_wall)
            current_right_wall = self.back_right_wall + ratio * (self.front_right_wall - self.back_right_wall)

            if self.state == "walk" or self.state == "jump":
                if keys[pygame.K_RIGHT]:
                    is_walking_input = True
                    if self.state == "walk":
                        currently_walking = True
                    self.santa_dir = "right"
                    self.hitbox.x += 5
                elif keys[pygame.K_LEFT]:
                    is_walking_input = True
                    if self.state == "walk":
                        currently_walking = True
                    self.santa_dir = "left"
                    self.hitbox.x -= 5

                if self.state == "walk":
                    if keys[pygame.K_UP]:
                        self.santa_ground_y -= 4
                        is_walking_input = True
                        currently_walking = True
                    elif keys[pygame.K_DOWN]:
                        self.santa_ground_y += 4
                        is_walking_input = True
                        currently_walking = True
                    # Clamp depth within arena
                    if self.santa_ground_y < self.min_ground_y:
                        self.santa_ground_y = self.min_ground_y
                    if self.santa_ground_y > self.max_ground_y:
                        self.santa_ground_y = self.max_ground_y

                # Clamp horizontal position within trapezoid walls
                if self.hitbox.centerx < current_left_wall:
                    self.hitbox.centerx = int(current_left_wall)
                if self.hitbox.centerx > current_right_wall:
                    self.hitbox.centerx = int(current_right_wall)

                if self.state == "walk" and keys[pygame.K_SPACE]:
                    self.state = "jump"
                    self.jump_frame = 0
                    self.vel_y = self.jump_power
                    self.jump_sfx.play()
                    currently_walking = False

                # Shoot music note
                if keys[pygame.K_z] and current_time - self.last_shoot_time > 300:
                    self.last_shoot_time = current_time
                    dir_val = 1 if self.santa_dir == "right" else -1
                    img = self.rhythm_img_r if dir_val == 1 else self.rhythm_img_l
                    note = MusicNote(self.hitbox.centerx, self.hitbox.centery - 10, dir_val, img)
                    self.music_notes.append(note)
                    if self.use_jingle:
                        self.jingle_sounds[self.jingle_index].play()
                        self.jingle_index = (self.jingle_index + 1) % len(self.jingle_sounds)
                    else:
                        self.shoot_sfx.play()

            # Physics
            self.vel_y += self.gravity
            self.hitbox.y += self.vel_y
            if self.hitbox.bottom >= self.santa_ground_y:
                self.hitbox.bottom = self.santa_ground_y
                self.vel_y = 0
                if self.state == "jump":
                    self.state = "walk"

            # Music note collisions
            for note in self.music_notes[:]:
                note.update()
                if note.rect.right < 0 or note.rect.left > GAME_WIDTH:
                    self.music_notes.remove(note)
                elif self.boss.alive and note.rect.colliderect(self.boss.rect):
                    self.boss.take_damage()
                    if note in self.music_notes:
                        self.music_notes.remove(note)

            # Falling snowball damage
            for sb in self.boss.falling_snowballs[:]:
                if self.state != "failed" and self.hitbox.colliderect(sb.rect):
                    self._take_damage(current_time)
                    self.boss.falling_snowballs.remove(sb)

            # Boss melee attack damage
            if self.boss.alive and self.boss.state == "attack" and self.boss.frame == 2:
                if self.hitbox.colliderect(self.boss.rect):
                    if abs(self.hitbox.bottom - self.boss.rect.bottom) < 40:
                        self._take_damage(current_time)

            self.boss.update(self.hitbox, self.snowball_img)
            if not self.boss.alive and self.win_timer is None:
                self.win_timer = current_time
                pygame.mixer.music.fadeout(2000)

        elif self.win_timer is not None:
            # Win condition — freeze player in place
            currently_walking = False
            self.state = "walk"
            self.santa_frame = 0
            self.vel_y = 0
        # Note: if state == "failed", do NOT reset state here — let failed play out

        # Step audio
        if currently_walking and not self.is_stepping:
            self.step_sfx.play(-1)
            self.is_stepping = True
        elif not currently_walking and self.is_stepping:
            self.step_sfx.stop()
            self.is_stepping = False

        # Animation tick
        if self.win_timer is None and current_time - self.last_anim_update > self.anim_speed:
            self.last_anim_update = current_time
            if self.state == "jump":
                self.jump_frame = (self.jump_frame + 1) % 4
            elif self.state == "failed":
                if self.failed_frame < 3:
                    self.failed_frame += 1
            elif self.state == "walk":
                if is_walking_input:
                    self.santa_frame = (self.santa_frame + 1) % 4
                else:
                    self.santa_frame = 0

        # Sprite selection
        if self.state == "jump":
            self.santa_image = self.anim_jump_r[self.jump_frame] if self.santa_dir == "right" else self.anim_jump_l[self.jump_frame]
        elif self.state == "failed":
            self.santa_image = self.anim_failed_r[self.failed_frame] if self.santa_dir == "right" else self.anim_failed_l[self.failed_frame]
        elif self.state == "walk":
            self.santa_image = self.anim_walk_r[self.santa_frame] if self.santa_dir == "right" else self.anim_walk_l[self.santa_frame]

        # Failed screen fade-out
        if self.failed_screen_timer is not None:
            elapsed = current_time - self.failed_screen_timer
            if elapsed > 1000:
                self.fade_alpha = min(255, int((elapsed - 1000) / 1500 * 255))
            if elapsed > 3500:
                return "restart"

        # Win screen fade-out
        if self.win_timer is not None:
            elapsed = current_time - self.win_timer
            if elapsed > 2000:
                self.fade_alpha = min(255, int(((elapsed - 2000) / 2500) * 255))
            if elapsed > 5000:
                return "boss_defeated"

        return None

    def draw(self, canvas):
        canvas.blit(self.bg_img, (0, 0))

        # Draw boss on upper floor behind guardrail
        if self.boss.floor == 2:
            if self.boss.alive or self.win_timer is None:
                canvas.blit(self.boss.image, self.boss.rect)
            else:
                lay_rect = self.lay_img.get_rect(midbottom=(self.boss.rect.centerx, self.boss.rect.bottom))
                canvas.blit(self.lay_img, lay_rect)

        canvas.blit(self.guardrail_img, (0, 0))

        # Draw Santa and boss on ground floor sorted by depth
        entities = [(self.hitbox.bottom, "santa")]
        if self.boss.floor == 1:
            if self.boss.alive or self.win_timer is None:
                entities.append((self.boss.rect.bottom, "boss"))
            else:
                entities.append((self.boss.rect.bottom, "lay"))
        entities.sort(key=lambda x: x[0])

        for y, entity_type in entities:
            if entity_type == "santa":
                img_rect = self.santa_image.get_rect(
                    midbottom=(self.hitbox.midbottom[0], self.hitbox.midbottom[1] + 10))
                canvas.blit(self.santa_image, img_rect)
            elif entity_type == "boss":
                canvas.blit(self.boss.image, self.boss.rect)
            elif entity_type == "lay":
                lay_rect = self.lay_img.get_rect(midbottom=(self.boss.rect.centerx, self.boss.rect.bottom))
                canvas.blit(self.lay_img, lay_rect)

        if self.win_timer is None:
            for sb in self.boss.falling_snowballs:
                sb.draw(canvas)
            for note in self.music_notes:
                note.draw(canvas)

        # Heart UI
        for i in range(self.max_hp):
            x = GAME_WIDTH - (self.max_hp - i) * 50 + 10
            y = 15
            canvas.blit(self.heart_img if i < self.hp else self.heart_empty_img, (x, y))

        # Boss HP bar
        if self.boss.alive and self.win_timer is None:
            bar_width = 600
            bar_height = 20
            bar_x = (GAME_WIDTH - bar_width) // 2
            bar_y = GAME_HEIGHT - 30
            pygame.draw.rect(canvas, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height))
            current_bar_width = int(bar_width * (self.boss.hp / self.boss.max_hp))
            if current_bar_width > 0:
                pygame.draw.rect(canvas, (180, 0, 0), (bar_x, bar_y, current_bar_width, bar_height))
            pygame.draw.rect(canvas, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)
            font = pygame.font.SysFont("Arial", 18, bold=True)
            text = font.render("DARK GRINCH", True, (255, 255, 255))
            canvas.blit(text, (bar_x + 10, bar_y - 25))

        # Fade overlay (failed or win)
        if (self.failed_screen_timer is not None or self.win_timer is not None) and self.fade_alpha > 0:
            self.fade_surface.fill((0, 0, 0, self.fade_alpha))
            canvas.blit(self.fade_surface, (0, 0))
            if self.failed_screen_timer is not None and self.fade_alpha > 100:
                text = self.failed_font.render("YOU FAILED", True, (255, 50, 50))
                text_rect = text.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2))
                canvas.blit(text, text_rect)