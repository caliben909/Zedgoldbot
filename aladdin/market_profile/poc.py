import numpy as np

class POC:
    def __init__(self, bins=50):
        self.bins = bins

    def calculate(self, prices, volumes):
        hist, edges = np.histogram(
            prices,
            bins=self.bins,
            weights=volumes
        )

        idx = np.argmax(hist)
        return (edges[idx] + edges[idx + 1]) / 2
