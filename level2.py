import pygame
from settings import *
import random


# ==========================================
# Snowball Class (with flying growth effect)
# ==========================================
class Snowball:
    def __init__(self, x, y, direction, base_img):
        self.base_img = base_img
        self.img = base_img
        self.rect = self.img.get_rect(center=(x, y))

        self.speed = 12 * direction

        self.scale_factor = 1.0
        self.growth_rate = 0.015

    def update(self):
        self.scale_factor += self.growth_rate
        new_w = int(self.base_img.get_width() * self.scale_factor)
        new_h = int(self.base_img.get_height() * self.scale_factor)
        self.img = pygame.transform.scale(self.base_img, (new_w, new_h))

        old_center = self.rect.center
        self.rect = self.img.get_rect(center=old_center)
        self.rect.x += self.speed

    def draw(self, canvas):
        canvas.blit(self.img, self.rect)


# ==========================================
# Grinch Enemy Boss Class
# ==========================================
class Grinch:
    def __init__(self, x, y, throw_frames, run_frames, snowball_img, shoot_sfx):
        self.throw_frames = throw_frames
        self.run_frames = run_frames
        self.snowball_img = snowball_img
        self.shoot_sfx = shoot_sfx

        self.image = self.throw_frames[0]
        self.rect = self.image.get_rect(midbottom=(x, y))

        self.state = "throw"
        self.frame = 0
        self.last_anim = pygame.time.get_ticks()
        self.anim_speed = 300

        self.shoot_timer = pygame.time.get_ticks()
        self.shoot_interval = random.randint(800, 1500)
        self.snowballs = []

        self.run_speed = 6
        self.alive = True

    def update(self, santa_x):
        current_time = pygame.time.get_ticks()

        if self.state == "throw" and santa_x > GAME_WIDTH - 450:
            self.state = "run"
            self.frame = 0

        if self.state == "throw":
            if current_time - self.last_anim > self.anim_speed:
                self.last_anim = current_time
                self.frame = (self.frame + 1) % len(self.throw_frames)
                self.image = self.throw_frames[self.frame]

            if current_time - self.shoot_timer > self.shoot_interval:
                self.shoot_timer = current_time
                self.shoot_interval = random.randint(800, 1500)
                sb = Snowball(self.rect.left, self.rect.centery - 20, -1, self.snowball_img)
                self.snowballs.append(sb)
                self.shoot_sfx.play()

        elif self.state == "run":
            self.rect.x += self.run_speed
            if current_time - self.last_anim > 100:
                self.last_anim = current_time
                self.frame = (self.frame + 1) % len(self.run_frames)
                self.image = self.run_frames[self.frame]

            if self.rect.left > GAME_WIDTH:
                self.alive = False

        for sb in self.snowballs[:]:
            sb.update()
            if sb.rect.right < -100 or sb.rect.left > GAME_WIDTH + 100:
                self.snowballs.remove(sb)

    def draw(self, canvas):
        if self.alive:
            canvas.blit(self.image, self.rect)
        for sb in self.snowballs:
            sb.draw(canvas)


# ==========================================
# Level 2 Main Class
# ==========================================
class Level2:
    def __init__(self, current_hp):
        # [Fixed]: Receive inherited HP, and use dynamic variable for max HP
        self.hp = current_hp
        self.max_hp = PLAYER_START_HP

        self.invincible_timer = -9999
        self.invincible_duration = 1500

        self.failed_screen_timer = None
        self.level_complete_timer = None  # [New]: Level clear fade-out timer
        self.fade_alpha = 0
        self.fade_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        self.failed_font = pygame.font.SysFont("Arial", 60, bold=True)

        self.vel_y = 0
        self.gravity = 0.8
        self.jump_power = -18
        self.state = "intro"

        cliff_y = GAME_HEIGHT // 2 + 120
        self.platforms = [
            pygame.Rect(-100, cliff_y, 350, 200),
            pygame.Rect(250, cliff_y + 10, 100, 20),
            pygame.Rect(350, cliff_y + 20, 100, 20),
            pygame.Rect(450, cliff_y + 30, 40, 20),
            pygame.Rect(600, cliff_y + 50, 80, 20),
            pygame.Rect(850, cliff_y + 40, 90, 20),
            pygame.Rect(940, cliff_y + 20, 90, 20),
            pygame.Rect(GAME_WIDTH - 250, cliff_y, 250, 200)
        ]

        self.bg_img = pygame.image.load("ISE ASSETS/background/background2.png").convert()
        self.bg_img = pygame.transform.scale(self.bg_img, (GAME_WIDTH, GAME_HEIGHT))

        heart_img = pygame.image.load("ISE ASSETS/assets/heart01.png").convert_alpha()
        self.heart_img = pygame.transform.scale(heart_img, (40, 40))
        heart_empty_img = pygame.image.load("ISE ASSETS/assets/heart02.png").convert_alpha()
        self.heart_empty_img = pygame.transform.scale(heart_empty_img, (40, 40))

        santa_w, santa_h = 70, 100

        def load_frames(paths, target_w, target_h):
            frames = []
            for p in paths:
                img = pygame.image.load(p).convert()
                img.set_colorkey(BLACK) # [Fixed] Used settings color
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
        self.anim_walk_r = load_frames([base + "walk01.png", base + "walk02.png", base + "walk03.png",
                                        base + "walk04.png", base + "walk05.png", base + "walk06.png"], santa_w,
                                       santa_h)
        self.anim_walk_l = [pygame.transform.flip(img, True, False) for img in self.anim_walk_r]
        self.anim_jump_r = load_frames([base + "jump01.png", base + "jump02.png", base + "jump03.png",
                                        base + "jump04.png", base + "jump05.png"], santa_w, santa_h)
        self.anim_jump_l = [pygame.transform.flip(img, True, False) for img in self.anim_jump_r]
        self.anim_failed_r = load_frames([base + "failed01.png", base + "failed02.png",
                                          base + "failed03.png", base + "failed04.png"], int(santa_w * 2.0),
                                         int(santa_h * 1.3))
        self.anim_failed_l = [pygame.transform.flip(img, True, False) for img in self.anim_failed_r]

        self.santa_dir = "right"
        self.santa_frame = 0
        self.jump_frame = 0
        self.failed_frame = 0
        self.santa_image = self.anim_walk_r[0]

        self.hitbox = pygame.Rect(0, 0, santa_w, santa_h)
        self.hitbox.midbottom = (-80, self.platforms[0].top)

        self.last_anim_update = pygame.time.get_ticks()
        self.anim_speed = 220

        g_base = "ISE ASSETS/sprite/grinchSprite/"

        def load_grinch(path, w=80, h=110):
            img = pygame.image.load(path).convert_alpha()
            return pygame.transform.scale(img, (w, h))

        throw_frames = [load_grinch(g_base + "throw01.png"), load_grinch(g_base + "throw02.png")]
        run_frames = [load_grinch(g_base + "run01.png"), load_grinch(g_base + "run02.png"),
                      load_grinch(g_base + "run03.png"), load_grinch(g_base + "run04.png")]

        sb_raw = pygame.image.load("ISE ASSETS/assets/snowball.png").convert()
        sb_raw.set_colorkey(BLACK) # [Fixed] Used settings color
        ratio = 30 / sb_raw.get_height()
        self.snowball_img = pygame.transform.scale(sb_raw, (int(sb_raw.get_width() * ratio), 30))

        pygame.mixer.music.load("ISE ASSETS/music/bgm02.mp3")
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)

        self.shoot_sfx = pygame.mixer.Sound("ISE ASSETS/music/shoot.wav")
        self.jump_sfx = pygame.mixer.Sound("ISE ASSETS/music/jump.wav")
        self.error_sfx = pygame.mixer.Sound("ISE ASSETS/music/error.wav")
        self.fail_sfx = pygame.mixer.Sound("ISE ASSETS/music/failed.wav")
        self.shoot_sfx.set_volume(0.5)
        self.jump_sfx.set_volume(0.2)
        self.error_sfx.set_volume(0.7)
        self.fail_sfx.set_volume(0.8)

        self.grinch = Grinch(GAME_WIDTH - 100, self.platforms[-1].top, throw_frames, run_frames, self.snowball_img,
                             self.shoot_sfx)

    def _take_damage(self, current_time):
        if self.state == "failed": return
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

        # ==========================================
        # 🌟 New: If fading out to clear the level, take over control (invincible + no gravity + auto walk right)
        # ==========================================
        if self.level_complete_timer is not None:
            self.hitbox.x += 4
            self.vel_y = 0  # Turn off gravity to prevent falling into the abyss
            is_walking_input = True
            self.santa_dir = "right"
            self.state = "walk"
        else:
            # --- Below is the normal gameplay logic (only executes before clearing the level) ---

            # 1. Intro animation (auto walk to the cliff)
            if self.state == "intro":
                self.hitbox.x += 3
                is_walking_input = True
                if self.hitbox.centerx > 100:
                    self.state = "walk"

            # 2. Player input control
            elif self.state == "walk" or self.state == "jump":
                if keys[pygame.K_RIGHT]:
                    is_walking_input = True
                    self.santa_dir = "right"
                    if self.hitbox.right < GAME_WIDTH or not self.grinch.alive:
                        self.hitbox.x += 5
                elif keys[pygame.K_LEFT]:
                    is_walking_input = True
                    self.santa_dir = "left"
                    if self.hitbox.left > 0:
                        self.hitbox.x -= 5

                if self.state == "walk" and keys[pygame.K_SPACE]:
                    self.state = "jump"
                    self.jump_frame = 0
                    self.vel_y = self.jump_power
                    self.jump_sfx.play()

            # 3. Physics and terrain collision
            self.vel_y += self.gravity
            self.hitbox.y += self.vel_y

            on_ground = False
            if self.state != "failed":
                for plat in self.platforms:
                    if self.hitbox.colliderect(plat) and self.vel_y >= 0:
                        if self.hitbox.bottom <= plat.top + 25:
                            self.hitbox.bottom = plat.top
                            self.vel_y = 0
                            on_ground = True
                            if self.state == "jump":
                                self.state = "walk"

            if not on_ground and self.state == "walk" and self.state != "intro":
                self.state = "jump"

            # Handling falling off the cliff
            if self.hitbox.top > GAME_HEIGHT and self.state != "failed":
                self._take_damage(current_time)
                if self.hp > 0:
                    self.hitbox.midbottom = (100, self.platforms[0].top)
                    self.vel_y = 0
                    self.state = "walk"

            # 4. Damage collision detection (with snowballs)
            for sb in self.grinch.snowballs[:]:
                if self.hitbox.colliderect(sb.rect) and self.state != "failed":
                    self._take_damage(current_time)
                    self.grinch.snowballs.remove(sb)

            # 5. Update enemy and animations
            self.grinch.update(self.hitbox.centerx)

        # ==========================================
        # 6. Animation state machine (runs normally during both gameplay and level clear)
        # ==========================================
        if current_time - self.last_anim_update > self.anim_speed:
            self.last_anim_update = current_time
            if self.state == "jump":
                self.jump_frame = (self.jump_frame + 1) % 5
            elif self.state == "failed":
                if self.failed_frame < 3: self.failed_frame += 1
            elif self.state == "walk" or self.state == "intro":
                if is_walking_input:
                    self.santa_frame = (self.santa_frame + 1) % 6
                else:
                    self.santa_frame = 0

        if self.state == "jump":
            self.santa_image = self.anim_jump_r[self.jump_frame] if self.santa_dir == "right" else self.anim_jump_l[
                self.jump_frame]
        elif self.state == "failed":
            self.santa_image = self.anim_failed_r[self.failed_frame] if self.santa_dir == "right" else \
                self.anim_failed_l[self.failed_frame]
        elif self.state == "walk" or self.state == "intro":
            self.santa_image = self.anim_walk_r[self.santa_frame] if self.santa_dir == "right" else self.anim_walk_l[
                self.santa_frame]

        # ==========================================
        # 7. Failure and level clear detection
        # ==========================================
        if self.failed_screen_timer is not None:
            elapsed = current_time - self.failed_screen_timer
            if elapsed > 1000: self.fade_alpha = min(255, int((elapsed - 1000) / 1500 * 255))
            if elapsed > 3500: return "restart"

        # Trigger level clear: Grinch ran away, player reached the far right, and timer hasn't started
        if not self.grinch.alive and self.hitbox.left > GAME_WIDTH and self.level_complete_timer is None:
            self.level_complete_timer = current_time
            pygame.mixer.music.fadeout(1500)

        # Fade to black calculation
        if self.level_complete_timer is not None:
            elapsed = current_time - self.level_complete_timer
            self.fade_alpha = min(255, int((elapsed / 1500) * 255))
            if elapsed > 2000:
                return "level_complete"

        return None

    def draw(self, canvas):
        canvas.blit(self.bg_img, (0, 0))

        self.grinch.draw(canvas)

        img_rect = self.santa_image.get_rect(midbottom=(self.hitbox.midbottom[0], self.hitbox.midbottom[1] + 10))
        canvas.blit(self.santa_image, img_rect)

        # [Modified]: Dynamic display based on settings
        for i in range(self.max_hp):
            x = GAME_WIDTH - (self.max_hp - i) * 50 + 10
            y = 15
            if i < self.hp:
                canvas.blit(self.heart_img, (x, y))
            else:
                canvas.blit(self.heart_empty_img, (x, y))

        # Draw fade-to-black effect (shared by both death and level clear)
        if (
            self.failed_screen_timer is not None or self.level_complete_timer is not None) and self.fade_alpha > 0:
            self.fade_surface.fill((0, 0, 0, self.fade_alpha)) # Transparency parameter, do not change to BLACK
            canvas.blit(self.fade_surface, (0, 0))

            # [Key]: Only display the red "YOU FAILED" text when actually dead
            if self.failed_screen_timer is not None and self.fade_alpha > 100:
                text = self.failed_font.render("YOU FAILED", True, RED) # [Fixed] Used settings color
                text_rect = text.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2))
                canvas.blit(text, text_rect)