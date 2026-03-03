import pygame
import os
from settings import *


class Cutscene:
    def __init__(self, start_img, end_img):
        self.images = []
        self.start_img = start_img
        print(f"Loading scene: {start_img} to {end_img}...")

        # 1. Batch load images
        for i in range(start_img, end_img + 1):
            filename = f"ISE ASSETS/scene/Scene{i}.png"
            if os.path.exists(filename):
                try:
                    img = pygame.image.load(filename).convert()
                    img = pygame.transform.smoothscale(img, (GAME_WIDTH, GAME_HEIGHT))
                    self.images.append(img)
                except Exception as e:
                    self.images.append(self.make_fallback(i))
            else:
                self.images.append(self.make_fallback(i))

        # ==========================================
        # 2. Subtitle System 📝
        # ==========================================
        try:
            self.font = pygame.font.SysFont("helvetica", 26)
        except:
            self.font = pygame.font.Font(None, 28)

        # Script / Subtitles dictionary
        self.subtitles = {
            1: "On Christmas Eve, a lonely and gloomy figure sneaked into the Christmas village — it was Grinch.",
            2: "After being misunderstood for many years and excluded from the joy of Christmas, Grinch gradually began to hate the laughter and happiness of the season.",
            3: "In his perspective, Christmas was just a reminder of how lonely he felt.",
            4: "On Christmas Eve, every child eagerly awaited the gifts Santa would bring, but strangely, the melody did not play.",
            5: "At that moment, Santa discovered that the gifts he had prepared for the children were missing, and he panicked.",
            6: "After investigating, he found several clumps of green hair.",
            7: "He immediately identified the thief — Grinch, a reclusive green creature who loathed Christmas and lived at the top of the mountain.",
            8: "Santa decided to follow the footprints up the mountain to retrieve the stolen gifts.",
            12: "Grinch told Santa, 'I didn't want to steal Christmas... I just didn't want to be alone.' Santa understood him and realized that Grinch's bitterness came from years of exclusion.",
            13: "Santa brought Grinch back to the village and told the villagers what had happened.",
            14: "The village children realized they should not judge a book by its cover and gradually accepted Grinch. He returned all the gifts to the children.",
            15: "In the end, Grinch and the villagers spent a joyful and unforgettable Christmas together around the campfire."
        }

        # ==========================================
        # 3. Pacing Controller (Cinematic slow pace) 🎥
        # ==========================================
        self.current_index = 0
        self.timer = pygame.time.get_ticks()

        # [Timing Configuration]
        # 1. Stay duration for each image to ensure subtitles can be read
        self.image_duration = 4500  # 4.5 seconds

        # 2. Transition speed for the silky "slow dissolve" effect
        self.fade_speed = 4  # Lower values mean slower transitions

        self.is_transitioning = False
        self.alpha = 0

    def make_fallback(self, num):
        """Creates a black surface if a scene image is missing"""
        s = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
        s.fill(BLACK) # [Fixed] Used settings constant
        try:
            font = pygame.font.Font(None, 80)
            text = font.render(f"Missing: Scene{num}.png", True, WHITE) # [Fixed] Used settings constant
            s.blit(text, (100, 300))
        except:
            pass
        return s

    def update(self, events):
        current_time = pygame.time.get_ticks()

        # Skip scene with SPACE key
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.is_transitioning = False
                self.alpha = 0
                self.current_index += 1
                self.timer = current_time

        if self.current_index >= len(self.images):
            return "finished"

        if not self.is_transitioning:
            if current_time - self.timer > self.image_duration:
                self.is_transitioning = True
        else:
            self.alpha += self.fade_speed
            if self.alpha >= 255:
                self.alpha = 0
                self.is_transitioning = False
                self.current_index += 1
                self.timer = current_time

        if self.current_index >= len(self.images):
            return "finished"

        return None

    def wrap_text(self, text, max_width):
        """Automatically splits long sentences into multiple lines based on width"""
        words = text.split(' ')
        lines = []
        current_line = []

        for word in words:
            test_line = ' '.join(current_line + [word])
            width, height = self.font.size(test_line)

            if width > max_width and current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                current_line.append(word)

        if current_line:
            lines.append(' '.join(current_line))

        return lines

    def draw_subtitle(self, canvas, text, center_x, center_y, alpha=255):
        """Renders text with a black outline for better visibility against backgrounds"""
        # Draw the 8-directional outline (shadow)
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
            shadow = self.font.render(text, True, BLACK) # [Fixed] Used settings constant
            shadow.set_alpha(alpha)
            shadow_rect = shadow.get_rect(center=(center_x, center_y))
            shadow_rect.x += dx
            shadow_rect.y += dy
            canvas.blit(shadow, shadow_rect)

        # Draw main text
        main_text = self.font.render(text, True, WHITE) # [Fixed] Used settings constant
        main_text.set_alpha(alpha)
        main_rect = main_text.get_rect(center=(center_x, center_y))
        canvas.blit(main_text, main_rect)

    def draw(self, canvas):
        if self.current_index < len(self.images):

            # 1. Background Image and Transition Handling
            canvas.blit(self.images[self.current_index], (0, 0))
            if self.is_transitioning:
                if self.current_index + 1 < len(self.images):
                    # Cross-fade to next image
                    next_img = self.images[self.current_index + 1]
                    next_img.set_alpha(self.alpha)
                    canvas.blit(next_img, (0, 0))
                else:
                    # Fade to black if it's the last image
                    fade_black = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
                    fade_black.fill(BLACK) # [Fixed] Used settings constant
                    fade_black.set_alpha(self.alpha)
                    canvas.blit(fade_black, (0, 0))

            # 2. Subtitle Rendering 📝
            current_scene_num = self.start_img + self.current_index
            if current_scene_num in self.subtitles:
                raw_text = self.subtitles[current_scene_num]
                lines = self.wrap_text(raw_text, GAME_WIDTH - 160)
                line_spacing = 35

                total_text_height = len(lines) * line_spacing
                y_pos = GAME_HEIGHT - 60 - total_text_height + (line_spacing // 2)

                # Sync subtitle transparency with the image transition
                text_alpha = 255
                if self.is_transitioning:
                    text_alpha = max(0, 255 - self.alpha)

                for line in lines:
                    self.draw_subtitle(canvas, line.strip(), GAME_WIDTH // 2, y_pos, text_alpha)
                    y_pos += line_spacing