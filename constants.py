from pygame import Vector2, Color

DISPLAY_SIZE = 700
CENTER = Vector2(DISPLAY_SIZE // 2, DISPLAY_SIZE // 2)

# I highly recommend that you don't change these it could ruin parts of the game
MOVE_SPEED = 2.5
BOT_SIZE = DISPLAY_SIZE // 35
TURN_SPEED = .06

FPS = 60
NUM_BOTS = 5  # max is 6

BOUNDARY_COLOR = Color(4, 0, 60)
B1_COLOR = Color(52, 142, 255) # blue
B2_COLOR = Color(255, 52, 52) # red
B3_COLOR = Color(72, 181, 39) # green
B4_COLOR = Color(247, 172, 34) # orange
B5_COLOR = Color(217, 58, 240) # purple
B6_COLOR = Color(60, 237, 205) # turquoise
BOT_COLORS = (B1_COLOR, B2_COLOR, B3_COLOR, B4_COLOR, B5_COLOR, B6_COLOR)