import os

def create_structure():
    # Define the directory tree
    folders = [
        'data/input',          # Raw mp3/wav files
        'data/stems',          # Separated vocals/drums/bass
        'src/analysis',        # FFT and signal processing logic
        'src/visualizer',      # Pygame/Graphics code
        'src/utils',           # Helper functions (file loading, etc)
        'output/frames',       # Individual image frames for video
        'output/renders'       # Final high-res exports
    ]

    files = {
        'src/main.py': '# Entry point for the application\n',
        'src/analysis/fft_engine.py': '# Logic for STFT and frequency binning\n',
        'src/visualizer/renderer.py': '# Logic for drawing shapes and patterns\n',
        'README.md': '# AuraSync\nAudio visualization project.',
        '.gitignore': '__pycache__/\n*.wav\n*.mp3\noutput/\n'
    }

    # Create folders
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"Created folder: {folder}")

    # Create files
    for path, content in files.items():
        with open(path, 'w') as f:
            f.write(content)
        print(f"Created file: {path}")

    print("\nProject 'AuraSync' initialized successfully!")

if __name__ == "__main__":
    create_structure()