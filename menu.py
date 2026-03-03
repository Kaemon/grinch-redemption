import pygame
from settings import *

# ==========================================
# Main Menu
# ==========================================
class Menu:
    def __init__(self):
        self.bg_img = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
        self.bg_img.fill(BG_COLOR)  # [Fixed] Uses global BG_COLOR constant

        self.font_title = pygame.font.SysFont("Arial", 80, bold=True)
        self.font_option = pygame.font.SysFont("Arial", 40, bold=True)

        self.options = ["START GAME", "CONTROLS", "QUIT"]
        self.current_index = 0

        self.last_input_time = pygame.time.get_ticks()

        # Controls the fade-to-black effect after clicking start
        self.is_starting = False
        self.start_game_timer = None
        self.fade_alpha = 0
        self.fade_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)

    def update(self, events):
        current_time = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()

        # If START GAME is clicked, handle the fade-out and ignore inputs
        if self.is_starting:
            elapsed = current_time - self.start_game_timer
            # Over 1500 ms (1.5s), alpha increases from 0 to 255 (fully black)
            self.fade_alpha = min(255, int((elapsed / 1500) * 255))

            # Actually send the signal to enter the cutscene after 1.5 seconds!
            if elapsed > 1500:
                return "start_game"
            return None  # Freeze operations during fade-out

        # Normal menu input logic
        if current_time - self.last_input_time > 150:
            if keys[pygame.K_UP]:
                self.current_index = (self.current_index - 1) % len(self.options)
                self.last_input_time = current_time
            elif keys[pygame.K_DOWN]:
                self.current_index = (self.current_index + 1) % len(self.options)
                self.last_input_time = current_time
            elif keys[pygame.K_RETURN] or keys[pygame.K_SPACE]:
                self.last_input_time = current_time
                selected = self.options[self.current_index]

                if selected == "START GAME":
                    # Instead of returning immediately, start fade-out animation and fade out music
                    self.is_starting = True
                    self.start_game_timer = current_time
                    pygame.mixer.music.fadeout(1500)
                elif selected == "CONTROLS":
                    return "controls"
                elif selected == "QUIT":
                    pygame.quit()
                    exit()
        return None

    def draw(self, canvas):
        canvas.blit(self.bg_img, (0, 0))

        # Draw a semi-transparent overlay to make text clearer
        overlay = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150)) # Using raw tuple for specific opacity layering
        canvas.blit(overlay, (0, 0))

        # [Fixed] Used RED constant from settings
        title = self.font_title.render("Grinch's Redemption", True, RED)
        canvas.blit(title, (GAME_WIDTH // 2 - title.get_width() // 2, 150))

        for i, opt in enumerate(self.options):
            # [Fixed] Used YELLOW and WHITE constants
            color = YELLOW if i == self.current_index else WHITE
            text = self.font_option.render(opt, True, color)

            # Draw a ">" arrow to indicate the current option
            if i == self.current_index:
                arrow = self.font_option.render("> ", True, color)
                canvas.blit(arrow, (GAME_WIDTH // 2 - text.get_width() // 2 - 40, 350 + i * 70))

            canvas.blit(text, (GAME_WIDTH // 2 - text.get_width() // 2, 350 + i * 70))

        # Drawing the fade surface
        if self.fade_alpha > 0:
            self.fade_surface.fill((0, 0, 0, self.fade_alpha))
            canvas.blit(self.fade_surface, (0, 0))


# ==========================================
# Controls Screen
# ==========================================
class ControlsScreen:
    def __init__(self):
        self.bg_img = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
        self.bg_img.fill(BG_COLOR) # [Fixed] Used BG_COLOR from settings

        self.overlay = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 200))  # Specific dark overlay

        self.title_font = pygame.font.SysFont("Arial", 60, bold=True)
        self.text_font = pygame.font.SysFont("Arial", 36)
        self.small_font = pygame.font.SysFont("Arial", 24, italic=True)

        # Prepare the control texts to display
        self.controls = [
            "LEFT / RIGHT Arrow : Move Left / Right",
            "UP Arrow : Interact / Move Up",
            "DOWN Arrow : Move Down (Depth)",
            "SPACE : Jump",
            "Z : Attack (Play Violin)"
        ]

    def update(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                # Press ENTER, ESC, or SPACE to return to the main menu
                if event.key in [pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_SPACE]:
                    return "back"
        return None

    def draw(self, canvas):
        canvas.blit(self.bg_img, (0, 0))
        canvas.blit(self.overlay, (0, 0))

        # [Fixed] Used YELLOW constant
        title = self.title_font.render("HOW TO PLAY", True, YELLOW)
        canvas.blit(title, (GAME_WIDTH // 2 - title.get_width() // 2, 100))

        # Draw controls
        start_y = 220
        for i, text in enumerate(self.controls):
            # [Fixed] Used WHITE constant
            surf = self.text_font.render(text, True, WHITE)
            canvas.blit(surf, (GAME_WIDTH // 2 - surf.get_width() // 2, start_y + i * 60))

        # Draw bottom return prompt
        # [Fixed] Used specific light gray for the prompt but WHITE for general visibility
        back_text = self.small_font.render("Press ENTER or ESC to return...", True, (150, 150, 150))
        canvas.blit(back_text, (GAME_WIDTH // 2 - back_text.get_width() // 2, GAME_HEIGHT - 80))