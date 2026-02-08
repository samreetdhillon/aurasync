# Logic for STFT and frequency binning
import librosa
import numpy as np

class AudioAnalyzer:
    def __init__(self, file_path):
        # Load the audio file
        # sr=None preserves the native sample rate
        self.y, self.sr = librosa.load(file_path, sr=None)
        
        # Perform Short-Time Fourier Transform (STFT)
        # n_fft is the window size; hop_length is the slide distance
        self.stft = np.abs(librosa.stft(self.y, n_fft=2048, hop_length=512))
        
        # Convert to decibels (log scale) for better visual contrast
        self.db_spectrogram = librosa.amplitude_to_db(self.stft, ref=np.max)

    def get_frequency_bins(self, frame_index, num_bins=16):
        """Extracts frequency intensity for a specific moment in time."""
        # Get the vertical slice of frequencies at this time frame
        spec_slice = self.stft[:, frame_index]
        
        # Split the slice into 'n' chunks (bins) and average the magnitude
        bins = np.array_split(spec_slice, num_bins)
        return [np.mean(b) for b in bins]

    def get_total_frames(self):
        return self.stft.shape[1]
    
    def get_vocal_intensity(self, frame_index):
        """Returns a value representing energy in the vocal frequency range."""
        # Human vocals are roughly 300Hz - 3000Hz. 
        # In an STFT with 1025 frequency bins, this is roughly index 14 to 140.
        vocal_slice = self.stft[14:140, frame_index]
        return np.mean(vocal_slice)
    
    def get_dominant_frequency(self, frame_index):
        """Returns the specific frequency (Hz) with the highest magnitude."""
        spec_slice = self.stft[:, frame_index]
        # Find the index of the maximum magnitude
        idx = np.argmax(spec_slice)
        
        # Convert index to Frequency in Hz
        # freq = idx * (sampling_rate / n_fft)
        freq = idx * (self.sr / 2048) 
        return freq

# Quick test logic
if __name__ == "__main__":
    # Test with a file in data/input/ (ensure you put one there!)
    analyzer = AudioAnalyzer('data/input/heat-waves.mp3')
    print(f"Total Frames: {analyzer.get_total_frames()}")
    pass