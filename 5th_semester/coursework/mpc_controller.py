import numpy as np
from scipy.optimize import minimize
from models import simulate_system_step

def cost_function(u_seq, x_current, N, delta, mu, Q, R, P):
    """
    Интегральная квадратичная стоимость на горизонте + терминальный штраф.
    """
    x = x_current.copy()
    J = 0.0
    
    for i in range(N):
        u = u_seq[i]
        stage_cost = (x.T @ Q @ x + R * (u ** 2)) * delta
        J += stage_cost
        x = simulate_system_step(x, u, delta, mu)
        
    terminal_cost = x.T @ P @ x
    J += terminal_cost
    return J


def terminal_constraint_fun(u_seq, x_current, N, delta, mu, P, alpha):
    """
    Нелинейное терминальное ограничение: x(T)^T * P * x(T) <= alpha
    """
    x = x_current.copy()
    for i in range(N):
        u = u_seq[i]
        x = simulate_system_step(x, u, delta, mu)
        
    return alpha - (x.T @ P @ x)


def solve_mpc_step(x_current, N, delta, mu, Q, R, P, alpha, u_min, u_max):
    """
    Решает задачу оптимизации методом SLSQP и возвращает оптимальное управление u(0).
    """
    u_init = np.zeros(N)
    bounds = [(u_min, u_max) for _ in range(N)]
    
    constraints = {
        'type': 'ineq',
        'fun': lambda u: terminal_constraint_fun(u, x_current, N, delta, mu, P, alpha)
    }
    
    result = minimize(
        cost_function,
        u_init,
        args=(x_current, N, delta, mu, Q, R, P),
        method='SLSQP',
        bounds=bounds,
        constraints=constraints,
        options={'maxiter': 100, 'disp': False}
    )
    
    if not result.success:
        print(f"Предупреждение оптимизатора: {result.message}")
        
    return result.x[0]