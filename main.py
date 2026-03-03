import pygame
import sys
from settings import *

from menu import Menu, ControlsScreen
from scene import Cutscene
from lastRoll import LastRoll

from level1 import Level1
from level2 import Level2
from level3 import Level3, BossLevel

pygame.init()
pygame.mixer.init()
window = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT))
canvas = pygame.Surface((GAME_WIDTH, GAME_HEIGHT)).convert()
pygame.display.set_caption("Grinch's Redemption")
clock = pygame.time.Clock()

current_hp = PLAYER_START_HP

STATE_MENU = "menu"
SCENE_1 = "scene_1-8"
LEVEL_1 = "level_1"
LEVEL_2 = "level_2"
SCENE_2 = "scene_9"
LEVEL_3 = "level_3"
SCENE_3 = "scene_10-11"
BOSS = "boss"
SCENE_4 = "scene_12-15"
LASTROLL = "lastroll"
CONTROLS_SCREEN = "controls_screen"

# ==========================================
# Debug switch: Normal game starts from Menu
# ==========================================
state = STATE_MENU
current_obj = Menu()

running = True
while running:
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False

    # --- Unified Update and Draw ---
    if current_obj:
        result = current_obj.update(events)
        current_obj.draw(canvas)

        # ==========================================
        # 🔄 State Machine: Handles screen transitions and HP passing
        # ==========================================

        # 1. Menu -> Scene 1
        if state == STATE_MENU and result == "start_game":
            state = SCENE_1
            current_obj = Cutscene(1, 8)

        # [New 1]: Menu -> Controls Screen
        elif state == STATE_MENU and result == "controls":
            state = CONTROLS_SCREEN
            current_obj = ControlsScreen()

        # [New 2]: Controls Screen -> Back to Menu
        elif state == CONTROLS_SCREEN and result == "back":
            state = STATE_MENU
            current_obj = Menu()

        # 2. Scene 1 -> Level 1
        elif state == SCENE_1 and result == "finished":
            state = LEVEL_1
            current_hp = PLAYER_START_HP # [Fixed] Full HP when entering Level 1
            current_obj = Level1(current_hp=current_hp)

        # 3. Level 1 Restart (Respawn with full HP in Level 1)
        elif state == LEVEL_1 and result == "restart":
            current_hp = PLAYER_START_HP # [Fixed]
            current_obj = Level1(current_hp=current_hp)

        # 4. Level 1 Clear -> Go directly to Level 2
        elif state == LEVEL_1 and result == "level_complete":
            print("Level 1 Success! Go to Level 2...")
            # [Key]: Record remaining HP upon clearing and pass it to Level 2!
            current_hp = current_obj.hp
            state = LEVEL_2
            current_obj = Level2(current_hp=current_hp)

        # 5. Level 2 Restart (Respawn with full HP in Level 2)
        elif state == LEVEL_2 and result == "restart":
            print(f"Level 2 Failed, HP reset to {PLAYER_START_HP}!") # [Fixed text]
            current_hp = PLAYER_START_HP # [Fixed]
            current_obj = Level2(current_hp=current_hp)

        # 6. Level 2 Clear -> Enter Scene 2 (Act 9)
        elif state == LEVEL_2 and result == "level_complete":
            print("Level 2 Success! Go to Scene 9...")
            state = SCENE_2
            current_obj = Cutscene(9, 9)

        # 7. Scene 2 Finished -> Enter Level 3
        elif state == SCENE_2 and result == "finished":
            print("Scene 2 Finished! Go to Level 3...")
            state = LEVEL_3
            current_obj = Level3(current_hp=current_hp)

        # 8. Level 3 Pick up violin and clear -> Enter Scene 3
        elif state == LEVEL_3 and result == "level_complete":
            print("Got the violin! Go to Scene 3...")
            # Record HP
            current_hp = current_obj.hp
            state = SCENE_3
            current_obj = Cutscene(10, 11)  # Assuming Scene 3 is acts 10 to 11

        # 9. Scene 3 Finished -> Enter final Boss fight!
        elif state == SCENE_3 and result == "finished":
            print("Boss Fight!")
            state = BOSS
            current_obj = BossLevel(current_hp=current_hp)

        # 10. Boss fight Restart
        elif state == BOSS and result == "restart":
            print(f"Failed, HP reset to {PLAYER_START_HP}!") # [Fixed text]
            current_hp = PLAYER_START_HP # [Fixed]
            current_obj = BossLevel(current_hp=current_hp)

        # 11. Boss fight Victory -> Enter Scene 4 (Ending Cutscene)
        elif state == BOSS and result == "boss_defeated":
            print("Boss defeated!!")
            state = SCENE_4
            current_obj = Cutscene(12, 15)

        # 12. Scene 4 Finished -> Credits (LastRoll)
        elif state == SCENE_4 and result == "finished":
            state = LASTROLL
            current_obj = LastRoll()

        # 13. LastRoll Finished -> Back to Menu
        elif state == LASTROLL and result == "menu":
            print("Game ended!")
            pygame.mixer.music.fadeout(1500)
            state = STATE_MENU
            current_obj = Menu()

    # --- Refresh Screen ---
    window.blit(canvas, (0, 0))
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()