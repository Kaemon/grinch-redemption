import pygame
from settings import *


class LastRoll:
    def __init__(self):
        print("--- Last Roll ---")

        # ==========================================
        # 1. Font Upgrade 🌟 (Movie Poster Level)
        # ==========================================
        try:
            # Epic font for titles (Georgia or Times New Roman)
            self.title_font = pygame.font.SysFont("georgia", 45, bold=True)
            # Clean font for names (Arial or Helvetica)
            self.name_font = pygame.font.SysFont("arial", 30)
        except:
            self.title_font = pygame.font.Font(None, 50)
            self.name_font = pygame.font.Font(None, 35)

        # 2. Credits List (Script)
        self.credits_text = [
            "Grinch's Redemption",
            "",
            "A Python & Pygame Project",
            "",
            "",
            "== LEAD DEVELOPER ==",
            "Kaemon Ng TP082265",
            "",
            "",
            "== LEVEL DESIGN ==",
            "Level 1 - Chan Xin Quan TP081941",
            "Level 2 - Sawraw Madub TP081108",
            "Level 3 - Chen Zheng Hao TP082375",
            "",
            "",
            "== ART & ANIMATION ==",
            "Group 16",
            "",
            "",
            "== SPECIAL THANKS ==",
            "To everyone who supported us",
            "",
            "",
            "",
            "",
            "Thanks for Playing!"
        ]

        # 3. Scrolling Control System
        self.y_scroll = GAME_HEIGHT + 50  # Starting Y position
        self.speed = 2  # Scrolling speed
        self.line_spacing = 50  # Compact line spacing

        # Audio Setup
        pygame.mixer.music.load("ISE ASSETS/music/bgm04.mp3")
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)

    def update(self, events):
        # 1. Allow the player to skip credits with ESC, SPACE, or ENTER
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_SPACE, pygame.K_ESCAPE, pygame.K_RETURN]:
                    return "menu"

        # 2. Make the text scroll up!
        self.y_scroll -= self.speed

        # 3. Check if credits are done
        last_line_index = len(self.credits_text) - 1
        last_line_y = self.y_scroll + (last_line_index * self.line_spacing)

        if last_line_y < -100:
            print("✅ Credits finished, returning to menu!")
            return "menu"

        return None

    def draw(self, canvas):
        # [Fixed] Used BLACK constant for background
        canvas.fill(BLACK)

        # Iterate through the credits list and draw line by line
        for i, line in enumerate(self.credits_text):
            if line == "":
                continue

            current_y = self.y_scroll + (i * self.line_spacing)

            if -100 < current_y < GAME_HEIGHT + 100:
                if line.startswith("==") or line == "Grinch's Redemption":
                    clean_line = line.replace("==", "").strip()
                    # [Fixed] Used YELLOW constant from settings
                    text_color = YELLOW
                    font_to_use = self.title_font
                else:
                    clean_line = line
                    # Soft light gray for names
                    text_color = (220, 220, 220)
                    font_to_use = self.name_font

                # ==========================================
                # 🌟 Drawing: Drop Shadow & Main Text
                # ==========================================
                # 1. Shadow (Fixed using BLACK constant)
                shadow = font_to_use.render(clean_line, True, BLACK)
                shadow_rect = shadow.get_rect(center=(GAME_WIDTH // 2 + 2, current_y + 2))
                canvas.blit(shadow, shadow_rect)

                # 2. Main Text
                text_surf = font_to_use.render(clean_line, True, text_color)
                text_rect = text_surf.get_rect(center=(GAME_WIDTH // 2, current_y))
                canvas.blit(text_surf, text_rect)