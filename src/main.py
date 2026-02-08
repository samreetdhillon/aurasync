import math
import pygame
import sys
import random
from analysis.cymatics_solver import get_chladni_vibration
from analysis.fft_engine import AudioAnalyzer

# Configuration
FILE_PATH = 'data/input/heat-waves.mp3'
WIDTH, HEIGHT = 1920, 1080
FPS = 60
BINS = 80 
SMOOTHING = 0.5 
BASE_RADIUS = 100 
CENTER = (WIDTH // 2, HEIGHT // 2)
ROTATION_SPEED = 0.005 # How fast the whole visual spins (in radians)

GLOW_TEMPLATE = pygame.Surface((12, 12), pygame.SRCALPHA)
pygame.draw.circle(GLOW_TEMPLATE, (100, 100, 255, 50), (6, 6), 6) # Faint outer
pygame.draw.circle(GLOW_TEMPLATE, (255, 255, 255, 200), (6, 6), 2) # Bright inner

# Configuration for Cymatics
PARTICLE_COUNT = 5000
PLATE_SIZE = 600
PLATE_RECT = pygame.Rect((WIDTH//2 - PLATE_SIZE//2, HEIGHT//2 - PLATE_SIZE//2, PLATE_SIZE, PLATE_SIZE))

class SandParticle:
    def __init__(self):
        # Random position inside the PLATE_RECT
        self.x = random.uniform(PLATE_RECT.left, PLATE_RECT.right)
        self.y = random.uniform(PLATE_RECT.top, PLATE_RECT.bottom)

    def move(self, freq, magnitude):
        # Normalize coordinates for the math function (0 to 1)
        nx = (self.x - PLATE_RECT.left) / PLATE_SIZE
        ny = (self.y - PLATE_RECT.top) / PLATE_SIZE
        
        # Check vibration at this spot
        vibe = get_chladni_vibration(nx, ny, freq)
        
        # If the plate is vibrating here, 'kick' the sand randomly
        # The 'kick' is stronger if the music is louder (magnitude)
        if vibe > 0.05:
            force = vibe * (magnitude * 0.5)
            self.x += random.uniform(-force, force)
            self.y += random.uniform(-force, force)
            
        # Keep particles inside the plate
        self.x = max(PLATE_RECT.left, min(self.x, PLATE_RECT.right))
        self.y = max(PLATE_RECT.top, min(self.y, PLATE_RECT.bottom))

    def draw(self, screen):
        # Draw sand as a tiny 1x1 or 2x2 white pixel
        pygame.draw.rect(screen, (230, 230, 200), (int(self.x), int(self.y), 2, 2))

class Particle:
    def __init__(self, x, y, angle, magnitude, color):
        self.x = x
        self.y = y
        # Particles inherit the rotation angle to fly out correctly
        self.vx = math.cos(angle) * (magnitude * 0.15)
        self.vy = math.sin(angle) * (magnitude * 0.15)
        self.life = 255
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 6 # Slower fade for better bloom

    def draw(self, screen):
        if self.life > 0:
            # 1. Use the pre-rendered template for the bloom
            # This is 100x faster than creating a new Surface inside draw()
            GLOW_TEMPLATE.set_alpha(self.life)
            screen.blit(GLOW_TEMPLATE, (int(self.x - 6), int(self.y - 6)))

            # 2. Draw Core (small, bright)
            # Drawing a single 1px circle is very cheap for the CPU
            pygame.draw.circle(screen, (255, 255, 255), (int(self.x), int(self.y)), 1)

def main():
    pygame.init()
    # Use DOUBLEBUF for smoother 1080p rendering
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
    pygame.display.set_caption("AuraSync Visualizer")
    clock = pygame.time.Clock()

    analyzer = AudioAnalyzer(FILE_PATH)
    pygame.mixer.music.load(FILE_PATH)
    pygame.mixer.music.play()

    prev_bars = [0] * BINS
    particles = []
    global_rotation = 0 # This tracks the 360-degree spin

    while True:
        screen.fill((3, 3, 7)) 

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        current_pos = pygame.mixer.music.get_pos() / 1000.0
        frame_idx = int(current_pos * (analyzer.sr / 512))

        if frame_idx < analyzer.get_total_frames():
            # 1. Get data first so we have bass_val for the shake
            half_bins = BINS // 2
            raw_data = analyzer.get_frequency_bins(frame_idx, num_bins=half_bins)
            bass_val = sum(raw_data[:3]) / 3 # Calculate this BEFORE the shake logic
            
            # 2. Now calculate Shake Offset
            shake_x, shake_y = 0, 0
            if bass_val > 2.0: 
                shake_x = random.randint(-4, 4)
                shake_y = random.randint(-4, 4)

            CURRENT_CENTER = (CENTER[0] + shake_x, CENTER[1] + shake_y)
            
            # 3. Rest of your drawing logic using CURRENT_CENTER...
            global_rotation += ROTATION_SPEED # Increment spin
            
            half_bins = BINS // 2
            raw_data = analyzer.get_frequency_bins(frame_idx, num_bins=half_bins)
            mirrored_bars = raw_data[::-1] + raw_data
            angle_step = (2 * math.pi) / len(mirrored_bars)

            # Vocal detection for color shifting
            vocal_energy = analyzer.get_vocal_intensity(frame_idx)
            is_vocal = vocal_energy > 1.5
            p_color = (255, 215, 0) if is_vocal else (0, 200, 255)

            for i, target_magnitude in enumerate(mirrored_bars):
                target_height = target_magnitude * 10
                actual_height = prev_bars[i] + (target_height - prev_bars[i]) * SMOOTHING
                prev_bars[i] = actual_height

                # Apply Global Rotation to the angle calculation
                angle = (i * angle_step) + global_rotation
                
                start_x = int(CURRENT_CENTER[0] + math.cos(angle) * BASE_RADIUS)
                start_y = int(CURRENT_CENTER[1] + math.sin(angle) * BASE_RADIUS)
                end_x = int(CURRENT_CENTER[0] + math.cos(angle) * (BASE_RADIUS + actual_height))
                end_y = int(CURRENT_CENTER[1] + math.sin(angle) * (BASE_RADIUS + actual_height))

                # --- DRAW NEON LINE (Bloom Effect) ---
                r = min(100 + int(actual_height * 4), 255)
                line_color = (r, 50, 255)
                
                # 1. The Glow (Thick, semi-transparent)
                # Note: Pygame doesn't support alpha on draw.line directly easily, 
                # so we draw a slightly darker wider line.
                pygame.draw.line(screen, (r//4, 12, 60), (start_x, start_y), (end_x, end_y), 8)
                
                # 2. The Core (Thin, bright)
                pygame.draw.line(screen, line_color, (start_x, start_y), (end_x, end_y), 2)

                if actual_height > 35 and random.random() > 0.85:
                    particles.append(Particle(end_x, end_y, angle, actual_height, p_color))

            for p in particles[:]:
                p.update()
                if p.life <= 0: particles.remove(p)
                else: p.draw(screen)

            # Pulsing center with glow
            bass_val = sum(raw_data[:3]) / 3
            pulse_radius = int(BASE_RADIUS + (bass_val * 1.5))
            pygame.draw.circle(screen, (40, 40, 100), CURRENT_CENTER, pulse_radius + 4, 1) # Outer glow ring
            pygame.draw.circle(screen, (200, 200, 255), CURRENT_CENTER, pulse_radius, 2) # Inner ring

        pygame.display.flip()
        clock.tick(FPS)
        # Create an 'export mode' flag
        EXPORT_MODE = True # Set to True only when you want to record

        if EXPORT_MODE:
            frame_num = pygame.mixer.music.get_pos() // 16 # Approx 60fps
            pygame.image.save(screen, f"output/frames/frame_{frame_num:05d}.png")

if __name__ == "__main__":
    main()