import pygame
from settings import *
import random

# ==========================================
# Snowball Class
# ==========================================
class Snowball:
    def __init__(self, x, y, direction, img):
        self.img = img
        self.rect = self.img.get_rect(center=(x, y))
        self.speed = 12 * direction

    def update(self):
        self.rect.x += self.speed

    def draw(self, canvas):
        canvas.blit(self.img, self.rect)


# ==========================================
# Snowman Class
# ==========================================
class Snowman:
    def __init__(self, x, y, walk_frames_r, walk_frames_l, snowball_img, ground_pos, shoot_sfx):
        self.walk_frames_r = walk_frames_r
        self.walk_frames_l = walk_frames_l
        self.snowball_img = snowball_img
        self.ground_pos = ground_pos + 10

        self.frame = 0
        self.dir = -1
        self.facing = "left"

        self.image = self.walk_frames_l[0]
        self.rect = self.image.get_rect(midbottom=(x, y))

        self.speed = 2
        self.vel_y = 0
        self.gravity = 0.8

        self.anim_speed = 200
        self.last_anim = pygame.time.get_ticks()

        self.shoot_timer = pygame.time.get_ticks()
        self.shoot_interval = random.randint(2000, 4000)

        self.snowballs = []
        self.alive = True

        self.will_turn = random.random() < 0.6
        self.turn_x = random.randint(GAME_WIDTH // 4, GAME_WIDTH // 2)

        self.shoot_sfx = shoot_sfx

    def update(self, world_scroll, blocks):
        current_time = pygame.time.get_ticks()

        self.rect.x -= world_scroll

        if self.will_turn and self.facing == "left" and self.rect.centerx < self.turn_x:
            self.dir = 1
            self.facing = "right"

        self.rect.x += self.speed * self.dir

        self.vel_y += self.gravity
        self.rect.y += self.vel_y

        if self.rect.bottom >= self.ground_pos:
            self.rect.bottom = self.ground_pos
            self.vel_y = 0

        for block in blocks:
            if self.rect.colliderect(block) and self.vel_y >= 0 and self.rect.bottom <= block.top + 20:
                self.rect.bottom = block.top
                self.vel_y = 0

        if current_time - self.last_anim > self.anim_speed:
            self.last_anim = current_time
            self.frame = (self.frame + 1) % 2
            self.image = self.walk_frames_l[self.frame] if self.facing == "left" else self.walk_frames_r[self.frame]

        if current_time - self.shoot_timer > self.shoot_interval:
            self.shoot_timer = current_time
            self.shoot_interval = random.randint(2000, 4000)
            sb = Snowball(self.rect.centerx, self.rect.centery, self.dir, self.snowball_img)
            self.snowballs.append(sb)
            self.shoot_sfx.play()

        for sb in self.snowballs[:]:
            sb.update()
            if sb.rect.right < -100 or sb.rect.left > GAME_WIDTH + 100:
                self.snowballs.remove(sb)

        if self.rect.right < -100:
            self.alive = False

    def draw(self, canvas):
        if self.alive:
            canvas.blit(self.image, self.rect)
        for sb in self.snowballs:
            sb.draw(canvas)


# ==========================================
# Level 1
# ==========================================
class Level1:
    def __init__(self, current_hp):
        self.hp = current_hp
        # [Fixed] Use the setting variable so the UI scales dynamically if max HP changes
        self.max_hp = PLAYER_START_HP
        self.invincible_timer = -9999
        self.invincible_duration = 1500

        self.failed_screen_timer = None
        self.fade_alpha = 0
        self.fade_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        self.failed_font = pygame.font.SysFont("Arial", 60, bold=True)

        self.ground_y = GAME_HEIGHT - 30
        self.santa_ground_pos = self.ground_y - 55

        self.world_speed = 5
        self.scroll_boundary = GAME_WIDTH // 2 - 150

        self.vel_y = 0
        self.gravity = 0.8
        self.jump_power = -20
        self.state = "walk"

        self.bg_img = pygame.image.load("ISE ASSETS/background/background1.png").convert()
        self.bg_img = pygame.transform.scale(self.bg_img, (GAME_WIDTH, GAME_HEIGHT))
        self.cloud_img = pygame.image.load("ISE ASSETS/assets/cloud.png").convert_alpha()
        self.cloud_img = pygame.transform.scale(self.cloud_img, (200, 100))
        self.tree_img = pygame.image.load("ISE ASSETS/assets/tree1.png").convert_alpha()
        self.tree_img = pygame.transform.scale(self.tree_img, (220, 300))
        self.xmas_tree_img = pygame.image.load("ISE ASSETS/assets/christmasTree.png").convert_alpha()
        self.xmas_tree_img = pygame.transform.scale(self.xmas_tree_img, (260, 360))
        self.house_img = pygame.image.load("ISE ASSETS/assets/santaHouse.png").convert_alpha()
        self.house_img = pygame.transform.scale(self.house_img, (580, 380))

        self.block_img = pygame.image.load("ISE ASSETS/assets/snowblock.png").convert_alpha()
        self.block_img = pygame.transform.scale(self.block_img, (150, 60))

        self.blocks = [
            self.block_img.get_rect(midbottom=(3500, self.santa_ground_pos - 110)),
            self.block_img.get_rect(midbottom=(3700, self.santa_ground_pos - 200)),
            self.block_img.get_rect(midbottom=(3900, self.santa_ground_pos - 150)),
            self.block_img.get_rect(midbottom=(4200, self.santa_ground_pos - 180)),
            self.block_img.get_rect(midbottom=(4600, self.santa_ground_pos - 170)),
            self.block_img.get_rect(midbottom=(5000, self.santa_ground_pos - 110)),
        ]

        heart_img = pygame.image.load("ISE ASSETS/assets/heart01.png").convert_alpha()
        self.heart_img = pygame.transform.scale(heart_img, (40, 40))
        heart_empty_img = pygame.image.load("ISE ASSETS/assets/heart02.png").convert_alpha()
        self.heart_empty_img = pygame.transform.scale(heart_empty_img, (40, 40))

        snowman_w, snowman_h = 80, 110

        def load_img(path, w, h):
            img = pygame.image.load(path).convert()
            img.set_colorkey(BLACK) # [Fixed] Used settings color
            return pygame.transform.scale(img, (w, h))

        sm_r1 = load_img("ISE ASSETS/sprite/snowmanSprite/walk01.png", snowman_w, snowman_h)
        sm_r2 = load_img("ISE ASSETS/sprite/snowmanSprite/walk02.png", snowman_w, snowman_h)
        self.snowman_walk_r = [sm_r1, sm_r2]
        self.snowman_walk_l = [pygame.transform.flip(sm_r1, True, False),
                               pygame.transform.flip(sm_r2, True, False)]

        sb_raw = pygame.image.load("ISE ASSETS/assets/snowball.png").convert()
        sb_raw.set_colorkey(BLACK) # [Fixed] Used settings color
        orig_w, orig_h = sb_raw.get_size()
        ratio = 30 / orig_h
        self.snowball_img = pygame.transform.scale(sb_raw, (int(orig_w * ratio), 30))

        self.snowmen = []
        self.snowman_timer = pygame.time.get_ticks()
        self.snowman_interval = random.randint(4000, 8000)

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
                x = (target_w - new_w) // 2
                y = target_h - new_h
                canvas.blit(img, (x, y))
                frames.append(canvas)
            return frames

        base = "ISE ASSETS/sprite/santaSprite/"

        self.anim_walk_r = load_frames([
            base + "walk01.png", base + "walk02.png", base + "walk03.png",
            base + "walk04.png", base + "walk05.png", base + "walk06.png",
        ], santa_w, santa_h)
        self.anim_walk_l = [pygame.transform.flip(img, True, False) for img in self.anim_walk_r]

        self.anim_jump_r = load_frames([
            base + "jump01.png", base + "jump02.png", base + "jump03.png",
            base + "jump04.png", base + "jump05.png",
        ], santa_w, santa_h)
        self.anim_jump_l = [pygame.transform.flip(img, True, False) for img in self.anim_jump_r]

        self.anim_failed_r = load_frames([
            base + "failed01.png", base + "failed02.png",
            base + "failed03.png", base + "failed04.png",
        ], int(santa_w * 2.0), int(santa_h * 1.3))
        self.anim_failed_l = [pygame.transform.flip(img, True, False) for img in self.anim_failed_r]

        self.santa_dir = "right"
        self.santa_frame = 0
        self.jump_frame = 0
        self.failed_frame = 0

        self.santa_image = self.anim_walk_r[0]
        self.hitbox = pygame.Rect(0, 0, santa_w, santa_h)
        self.hitbox.midbottom = (200, self.santa_ground_pos)

        self.last_anim_update = pygame.time.get_ticks()
        self.anim_speed = 220

        self.house_rect = self.house_img.get_rect(midbottom=(5, self.ground_y))
        self.xmas_tree_rect = self.xmas_tree_img.get_rect(midbottom=(165, self.ground_y - 40))

        self.clouds = [
            self.cloud_img.get_rect(midtop=(200, 10)),
            self.cloud_img.get_rect(midtop=(700, 50)),
            self.cloud_img.get_rect(midtop=(1200, 20)),
            self.cloud_img.get_rect(midtop=(1800, 60)),
            self.cloud_img.get_rect(midtop=(2400, 40)),
            self.cloud_img.get_rect(midtop=(2900, 10)),
            self.cloud_img.get_rect(midtop=(3400, 50)),
            self.cloud_img.get_rect(midtop=(4000, 20))
        ]
        self.cloud_gaps = [500, 500, 600, 600, 500, 500, 600, 800]
        self.cloud_gap_index = 0

        self.trees = [
            self.tree_img.get_rect(midbottom=(950, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(1000, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(1150, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(1400, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(1450, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(1700, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(1800, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(1900, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(2250, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(2300, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(2450, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(2700, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(2750, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(3000, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(3100, self.ground_y - 40)),
            self.tree_img.get_rect(midbottom=(3200, self.ground_y - 40))
        ]
        self.tree_gaps = [50, 150, 250, 50, 250, 100, 100, 350]
        self.gap_index = 0

        pygame.mixer.music.load("ISE ASSETS/music/bgm01.mp3")
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(0)

        self.shoot_sfx = pygame.mixer.Sound("ISE ASSETS/music/shoot.wav")
        self.jump_sfx = pygame.mixer.Sound("ISE ASSETS/music/jump.wav")
        self.error_sfx = pygame.mixer.Sound("ISE ASSETS/music/error.wav")
        self.fail_sfx = pygame.mixer.Sound("ISE ASSETS/music/failed.wav")

        self.shoot_sfx.set_volume(0.5)
        self.fail_sfx.set_volume(0.8)
        self.error_sfx.set_volume(0.7)
        self.jump_sfx.set_volume(0.2)

        self.start_time = pygame.time.get_ticks()
        self.music_duration = 159000
        self.end_phase_triggered = False
        self.scrolling_locked = False

        sign_raw = pygame.image.load("ISE ASSETS/assets/signboard.png").convert_alpha()
        self.signboard_img = pygame.transform.scale(sign_raw, (120, 120))

        gift_raw = pygame.image.load("ISE ASSETS/assets/gift.png").convert_alpha()
        self.gift_img = pygame.transform.scale(gift_raw, (80, 60))

        self.sign_rect = None
        self.gift_rect = None

        self.dialogue_active = False
        self.dialogue_step = 0
        self.dialogue_texts = [
            "Signboard: 'If I can't have Christmas, no one should!!!'",
            "Santa: 'Is Grinch really a bad person, or just a wounded one?'"
        ]
        self.dialogue_font = pygame.font.SysFont("Arial", 26, bold=True)
        self.can_exit = False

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

    def _spawn_snowman(self):
        spawn_x = GAME_WIDTH + 100
        spawn_y = self.santa_ground_pos

        nearby_blocks = [b for b in self.blocks if GAME_WIDTH - 200 < b.centerx < GAME_WIDTH + 300]

        if nearby_blocks and random.random() < 0.4:
            chosen_block = random.choice(nearby_blocks)
            spawn_x = chosen_block.centerx
            spawn_y = chosen_block.top

        sm = Snowman(spawn_x, spawn_y,
                     self.snowman_walk_r, self.snowman_walk_l,
                     self.snowball_img, self.santa_ground_pos,
                     self.shoot_sfx)
        self.snowmen.append(sm)

    def update(self, events):
        keys = pygame.key.get_pressed()
        current_time = pygame.time.get_ticks()
        is_walking_input = False

        elapsed_time = current_time - self.start_time
        if elapsed_time > (self.music_duration - 3000) and not self.end_phase_triggered:
            self.end_phase_triggered = True
            spawn_x = GAME_WIDTH + 200
            self.sign_rect = self.signboard_img.get_rect(midbottom=(spawn_x, self.santa_ground_pos + 15))
            self.gift_rect = self.gift_img.get_rect(midbottom=(spawn_x + 50, self.santa_ground_pos + 15))

        if self.state == "walk":
            if keys[pygame.K_SPACE]:
                self.state = "jump"
                self.jump_frame = 0
                self.vel_y = self.jump_power
                self.jump_sfx.play()

            if self.end_phase_triggered and self.sign_rect:
                if (self.hitbox.colliderect(self.sign_rect) or self.hitbox.colliderect(self.gift_rect)):
                    if keys[pygame.K_UP] and not self.dialogue_active and not self.can_exit:
                        self.dialogue_active = True
                        self.state = "dialogue"
                        self.vel_y = 0

        elif self.state == "dialogue":
            for event in events:
                if event.type == pygame.KEYDOWN and (event.key == pygame.K_SPACE or event.key == pygame.K_UP):
                    self.dialogue_step += 1
                    if self.dialogue_step >= len(self.dialogue_texts):
                        self.dialogue_active = False
                        self.state = "walk"
                        self.can_exit = True
            return None

        self.vel_y += self.gravity
        self.hitbox.y += self.vel_y

        if self.hitbox.bottom >= self.santa_ground_pos:
            self.hitbox.bottom = self.santa_ground_pos
            self.vel_y = 0
            if self.state == "jump":
                self.state = "walk"

        world_scroll = 0

        if self.end_phase_triggered and self.sign_rect and self.sign_rect.centerx <= GAME_WIDTH - 250:
            self.scrolling_locked = True

        if self.state != "failed":
            if keys[pygame.K_RIGHT]:
                is_walking_input = True
                self.santa_dir = "right"
                if self.hitbox.centerx < self.scroll_boundary and not self.scrolling_locked:
                    self.hitbox.x += self.world_speed
                elif not self.scrolling_locked:
                    world_scroll = self.world_speed
                    self.house_rect.x -= self.world_speed
                    self.xmas_tree_rect.x -= self.world_speed
                    for tree in self.trees: tree.x -= self.world_speed
                    for cloud in self.clouds: cloud.x -= (self.world_speed - 4)
                    for block in self.blocks: block.x -= self.world_speed
                    if self.sign_rect: self.sign_rect.x -= self.world_speed
                    if self.gift_rect: self.gift_rect.x -= self.world_speed
                else:
                    if not self.can_exit:
                        if self.hitbox.right < GAME_WIDTH:
                            self.hitbox.x += self.world_speed
                    else:
                        self.hitbox.x += self.world_speed
                        if self.hitbox.left > GAME_WIDTH + 20:
                            pygame.mixer.music.stop()
                            return "level_complete"
            elif keys[pygame.K_LEFT]:
                is_walking_input = True
                self.santa_dir = "left"
                if self.hitbox.left > 0:
                    self.hitbox.x -= self.world_speed

        on_block = False

        for block in self.blocks:
            if self.hitbox.colliderect(block):
                if self.vel_y >= 0 and self.hitbox.bottom <= block.top + 20:
                    self.hitbox.bottom = block.top
                    self.vel_y = 0
                    on_block = True
                    if self.state == "jump":
                        self.state = "walk"
                elif self.vel_y < 0 and self.hitbox.top >= block.bottom - 15:
                    self.hitbox.top = block.bottom
                    self.vel_y = 0

        if on_block and self.state == "walk" and keys[pygame.K_SPACE]:
            self.state = "jump"
            self.jump_frame = 0
            self.vel_y = self.jump_power
            self.jump_sfx.play()

        if not on_block and self.state == "walk" and self.hitbox.bottom < self.santa_ground_pos:
            self.state = "jump"

        for sm in self.snowmen[:]:
            if sm.alive and self.hitbox.colliderect(sm.rect):
                stomping = (self.vel_y > 2 and
                            self.hitbox.bottom <= sm.rect.top + 20 and
                            self.hitbox.bottom >= sm.rect.top - 15)
                if stomping:
                    sm.alive = False
                    self.vel_y = self.jump_power * 0.6
                    self.state = "jump"
                    self.jump_sfx.play()
                else:
                    self._take_damage(current_time)

            for sb in sm.snowballs[:]:
                if self.hitbox.colliderect(sb.rect):
                    self._take_damage(current_time)
                    sm.snowballs.remove(sb)

        if not self.end_phase_triggered and (current_time - self.snowman_timer > self.snowman_interval):
            self.snowman_timer = current_time
            self.snowman_interval = random.randint(4000, 8000)
            self._spawn_snowman()

        for sm in self.snowmen[:]:
            sm.update(world_scroll, self.blocks)
            if not sm.alive and len(sm.snowballs) == 0:
                self.snowmen.remove(sm)

        if current_time - self.last_anim_update > self.anim_speed:
            self.last_anim_update = current_time
            if self.state == "jump":
                self.jump_frame = (self.jump_frame + 1) % 5
            elif self.state == "failed":
                if self.failed_frame < 3:
                    self.failed_frame += 1
            elif self.state == "walk":
                if is_walking_input:
                    self.santa_frame = (self.santa_frame + 1) % 6
                else:
                    self.santa_frame = 0

        if self.state == "jump":
            self.santa_image = self.anim_jump_r[self.jump_frame] if self.santa_dir == "right" else self.anim_jump_l[self.jump_frame]
        elif self.state == "failed":
            self.santa_image = self.anim_failed_r[self.failed_frame] if self.santa_dir == "right" else self.anim_failed_l[self.failed_frame]
        elif self.state == "walk":
            self.santa_image = self.anim_walk_r[self.santa_frame] if self.santa_dir == "right" else self.anim_walk_l[self.santa_frame]

        if self.trees[0].right < -150:
            recycled_tree = self.trees.pop(0)
            new_x = max(self.trees[-1].centerx + self.tree_gaps[self.gap_index], GAME_WIDTH + 150)
            recycled_tree.midbottom = (new_x, self.ground_y - 40)
            self.trees.append(recycled_tree)
            self.gap_index = (self.gap_index + 1) % len(self.tree_gaps)

        if self.clouds[0].right < -150:
            recycled_cloud = self.clouds.pop(0)
            new_x = max(self.clouds[-1].centerx + self.cloud_gaps[self.cloud_gap_index], GAME_WIDTH + 150)
            recycled_cloud.midtop = (new_x, recycled_cloud.top)
            self.clouds.append(recycled_cloud)
            self.cloud_gap_index = (self.cloud_gap_index + 1) % len(self.cloud_gaps)

        if not self.end_phase_triggered:
            if self.blocks[0].right < -150:
                recycled_block = self.blocks.pop(0)
                if random.random() < 0.75:
                    gap = random.randint(200, 600)
                    height = random.choice([self.santa_ground_pos - 110, self.santa_ground_pos - 150,
                                            self.santa_ground_pos - 170, self.santa_ground_pos - 200])
                else:
                    gap = random.randint(1500, 2500)
                    height = self.santa_ground_pos - 110
                new_x = max(self.blocks[-1].centerx + gap, GAME_WIDTH + 150)
                recycled_block.midbottom = (new_x, height)
                self.blocks.append(recycled_block)

        if self.failed_screen_timer is not None:
            elapsed = current_time - self.failed_screen_timer
            if elapsed > 1000:
                self.fade_alpha = min(255, int((elapsed - 1000) / 1500 * 255))
            if elapsed > 3500:
                return "restart"

        return None

    def draw(self, canvas):
        canvas.blit(self.bg_img, (0, 0))
        for cloud in self.clouds: canvas.blit(self.cloud_img, cloud)
        for tree in self.trees: canvas.blit(self.tree_img, tree)
        for block in self.blocks: canvas.blit(self.block_img, block)
        canvas.blit(self.xmas_tree_img, self.xmas_tree_rect)
        canvas.blit(self.house_img, self.house_rect)

        if self.end_phase_triggered and self.sign_rect:
            canvas.blit(self.signboard_img, self.sign_rect)
            canvas.blit(self.gift_img, self.gift_rect)

        for sm in self.snowmen: sm.draw(canvas)
        img_rect = self.santa_image.get_rect(midbottom=(self.hitbox.midbottom[0], self.hitbox.midbottom[1] + 10))
        canvas.blit(self.santa_image, img_rect)

        for i in range(self.max_hp):
            x = GAME_WIDTH - (self.max_hp - i) * 50 + 10
            y = 15
            if i < self.hp:
                canvas.blit(self.heart_img, (x, y))
            else:
                canvas.blit(self.heart_empty_img, (x, y))

        if self.failed_screen_timer is not None and self.fade_alpha > 0:
            self.fade_surface.fill((0, 0, 0, self.fade_alpha))  # The fourth parameter manages transparency, do not change to BLACK!
            canvas.blit(self.fade_surface, (0, 0))

            if self.fade_alpha > 100:
                text = self.failed_font.render("YOU FAILED", True, RED) # [Fixed] Used settings color
                text_rect = text.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2))
                canvas.blit(text, text_rect)

        if self.dialogue_active:
            box_rect = pygame.Rect(40, GAME_HEIGHT - 130, GAME_WIDTH - 80, 80)
            pygame.draw.rect(canvas, BLACK, box_rect) # [Fixed] Used settings color
            pygame.draw.rect(canvas, WHITE, box_rect, 3) # [Fixed] Used settings color

            text_surface = self.dialogue_font.render(self.dialogue_texts[self.dialogue_step], True, WHITE) # [Fixed] Used settings color
            canvas.blit(text_surface, (box_rect.x + 20, box_rect.y + 25))