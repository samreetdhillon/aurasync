import numpy as np

def get_chladni_vibration(x, y, freq):
    """
    Calculates vibration intensity at a point (x, y) for a given frequency.
    x, y are normalized coordinates (0 to 1).
    """
    # Map frequency to Chladni 'modes' (n, m)
    # This is a simplification: higher freq = higher mode integers
    n = int(freq / 100) % 10 + 2
    m = int(freq / 250) % 10 + 3
    
    # The Chladni Equation
    # We use pi * x because the plate is a boundary system
    vibration = np.cos(n * np.pi * x) * np.cos(m * np.pi * y) - \
                np.cos(m * np.pi * x) * np.cos(n * np.pi * y)
                
    return abs(vibration)