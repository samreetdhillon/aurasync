import pygame
import numpy as np
import sys
from analysis.fft_engine import AudioAnalyzer

# Configuration
FILE_PATH = 'data/input/suzume.mp3'  # Change this to your audio file path
WIDTH, HEIGHT = 800, 800
FPS = 60
PARTICLE_COUNT = 15000 # Bumped up for even better density
PLATE_SIZE = 800
CENTER = (WIDTH // 2, HEIGHT // 2)

# Plate Bounds
LEFT, RIGHT = CENTER[0] - PLATE_SIZE // 2, CENTER[0] + PLATE_SIZE // 2
TOP, BOTTOM = CENTER[1] - PLATE_SIZE // 2, CENTER[1] + PLATE_SIZE // 2

def get_chladni_vibration(x_norm, y_norm, freq, mode_divisor):
    """Calculates complex Chladni modes with an irregular multiplier for organic shapes."""
    n = (freq / mode_divisor) + 2.0
    # Using 1.33 instead of 1.5 breaks the perfect square 'grid' look
    m = (freq / (mode_divisor * 1.33)) + 3.0
    
    # Adding 0.01 shift to break the diagonal 'safe zone'
    vibe = np.cos(n * np.pi * x_norm) * np.cos(m * np.pi * y_norm) + \
           np.cos(m * np.pi * (y_norm + 0.01)) * np.cos(n * np.pi * (x_norm + 0.01))
    
    return np.abs(vibe)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Cymatics Simulation - Sand Art Mode")
    clock = pygame.time.Clock()

    analyzer = AudioAnalyzer(FILE_PATH)
    pygame.mixer.music.load(FILE_PATH)
    pygame.mixer.music.play()

    # NumPy arrays for massive speed with 15k particles
    particles_x = np.random.uniform(LEFT, RIGHT, PARTICLE_COUNT)
    particles_y = np.random.uniform(TOP, BOTTOM, PARTICLE_COUNT)
    vibrations = np.zeros(PARTICLE_COUNT)

    while True:
        # Deep space background
        screen.fill((10, 10, 15)) 
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        current_pos = pygame.mixer.music.get_pos() / 1000.0
        frame_idx = int(current_pos * (analyzer.sr / 512))

        if frame_idx < analyzer.get_total_frames():
            # 1. ANALYZE
            all_bins = analyzer.get_frequency_bins(frame_idx, num_bins=32)
            dom_freq = analyzer.get_dominant_frequency(frame_idx)
            
            # 2. PHYSICS
            x_norm = (particles_x - LEFT) / PLATE_SIZE
            y_norm = (particles_y - TOP) / PLATE_SIZE

            # Calculate 3 layers of resonance
            v_dom = get_chladni_vibration(x_norm, y_norm, dom_freq, 40)
            v_bass = get_chladni_vibration(x_norm, y_norm, dom_freq * 0.5, 20)
            v_high = get_chladni_vibration(x_norm, y_norm, dom_freq * 2.0, 80)

            new_vibrations = (v_dom * 0.6) + (v_bass * 0.3) + (v_high * 0.1)
            
            # Weighted average smoothing (Adds up to 1.0)
            vibrations = (vibrations * 0.85) + (new_vibrations * 0.15)
            
            # Intensity based on overall volume
            intensity = np.mean(all_bins) * 20 

            # 3. KICK THE SAND
            mask = vibrations > 0.05 
            kick = vibrations[mask] * intensity
            
            particles_x[mask] += np.random.uniform(-kick, kick, size=np.sum(mask))
            particles_y[mask] += np.random.uniform(-kick, kick, size=np.sum(mask))

            # 4. DRAWING
            particles_x = np.clip(particles_x, LEFT, RIGHT)
            particles_y = np.clip(particles_y, TOP, BOTTOM)

            # Color Math Fix: Ensuring values stay between 0 and 255
            hue = int(np.clip(dom_freq / 4, 0, 255))
            r = int(np.clip(255 - hue, 0, 255))
            g = int(np.clip(200 + (hue // 4), 0, 255))
            b = hue

            for i in range(PARTICLE_COUNT):
                if vibrations[i] < 0.12:
                    screen.set_at((int(particles_x[i]), int(particles_y[i])), (r, g, b))
                else:
                    screen.set_at((int(particles_x[i]), int(particles_y[i])), (40, 40, 60))

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()