import pygame
import numpy as np
import sys
import random
from analysis.fft_engine import AudioAnalyzer

# Configuration
FILE_PATH = 'data/input/heat-waves.mp3'
WIDTH, HEIGHT = 1000, 1000  # Square window for a square plate
FPS = 60
PARTICLE_COUNT = 8000
PLATE_SIZE = 700
CENTER = (WIDTH // 2, HEIGHT // 2)

# Plate Bounds
LEFT = CENTER[0] - PLATE_SIZE // 2
RIGHT = CENTER[0] + PLATE_SIZE // 2
TOP = CENTER[1] - PLATE_SIZE // 2
BOTTOM = CENTER[1] + PLATE_SIZE // 2

def get_chladni_vibration(x_norm, y_norm, freq):
    """The math that defines where the sand gathers."""
    # Map frequency to 'modes' n and m
    # These coefficients create the complexity of the pattern
    n = int(freq / 80) % 8 + 2
    m = int(freq / 150) % 8 + 3
    
    # Chladni Equation: cos(nπx)cos(mπy) - cos(mπx)cos(nπy)
    vibe = np.cos(n * np.pi * x_norm) * np.cos(m * np.pi * y_norm) - \
           np.cos(m * np.pi * x_norm) * np.cos(n * np.pi * y_norm)
    return np.abs(vibe)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Cymatics Simulation - Chladni Plate")
    clock = pygame.time.Clock()

    analyzer = AudioAnalyzer(FILE_PATH)
    pygame.mixer.music.load(FILE_PATH)
    pygame.mixer.music.play()

    # Initialize Sand Particles (Randomly scattered on the plate)
    # Using NumPy arrays for speed
    particles_x = np.random.uniform(LEFT, RIGHT, PARTICLE_COUNT)
    particles_y = np.random.uniform(TOP, BOTTOM, PARTICLE_COUNT)

    while True:
        screen.fill((20, 20, 25)) # Dark metal plate color
        
        # Draw the plate boundary
        pygame.draw.rect(screen, (40, 40, 50), (LEFT, TOP, PLATE_SIZE, PLATE_SIZE), 2)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        current_pos = pygame.mixer.music.get_pos() / 1000.0
        frame_idx = int(current_pos * (analyzer.sr / 512))

        if frame_idx < analyzer.get_total_frames():
            # 1. Analysis
            freq = analyzer.get_dominant_frequency(frame_idx)
            # Use the energy of the bass/mids to drive the 'shake' intensity
            intensity = np.mean(analyzer.get_frequency_bins(frame_idx, 10)) * 5

            # 2. Physics Update (Vectorized for speed)
            # Normalize coordinates to 0.0 - 1.0 for the math
            x_norm = (particles_x - LEFT) / PLATE_SIZE
            y_norm = (particles_y - TOP) / PLATE_SIZE
            
            # Calculate vibration for all particles at once
            vibrations = get_chladni_vibration(x_norm, y_norm, freq)
            
            # Particles in high vibration areas get 'kicked'
            # We add random noise to particles proportional to their vibration level
            mask = vibrations > 0.1
            kick = vibrations[mask] * intensity
            
            particles_x[mask] += np.random.uniform(-kick, kick, size=np.sum(mask))
            particles_y[mask] += np.random.uniform(-kick, kick, size=np.sum(mask))

            # 3. Constrain to plate
            particles_x = np.clip(particles_x, LEFT, RIGHT)
            particles_y = np.clip(particles_y, TOP, BOTTOM)

            # 4. Drawing
            # Using a pixel array or small rects to represent sand
            for i in range(PARTICLE_COUNT):
                # Color sand slightly based on how much it's moving
                color = (255, 255, 240) if vibrations[i] < 0.2 else (180, 180, 150)
                screen.set_at((int(particles_x[i]), int(particles_y[i])), color)

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()