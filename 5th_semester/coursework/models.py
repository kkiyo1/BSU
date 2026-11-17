import numpy as np
from config import MU

def simulate_system_step(x_curr, u, delta, mu=MU):
    """
    Один шаг интегрирования нелинейной системы методом Эйлера.
    """
    x1, x2 = x_curr[0], x_curr[1]
    dx1 = x2 + u * (mu + (1 - mu) * x1)
    dx2 = x1 + u * (mu - 4 * (1 - mu) * x2)
    
    x_next = x_curr + np.array([dx1, dx2]) * delta
    return x_next