import numpy as np
from config import MU


def simulate_system_step(x_curr, u, delta, mu=MU):
    """
    Один шаг интегрирования нелинейной системы методом Эйлера.
    Поддерживает векторное управление u формы (m,) или скаляр при m = 1.
    """
    x_vec = np.asarray(x_curr, dtype=float)
    u_vec = np.atleast_1d(np.asarray(u, dtype=float))

    x1, x2 = x_vec[0], x_vec[1]
    u1 = u_vec[0]

    # Нелинейная динамика системы (при mu = 0.5 дает dx1 = x2 + 0.5*u1, dx2 = x1 - 1.5*u1)
    dx1 = x2 + u1 * (mu + (1.0 - mu) * x1)
    dx2 = x1 + u1 * (mu - 4.0 * (1.0 - mu) * x2)

    return x_vec + np.array([dx1, dx2], dtype=float) * delta