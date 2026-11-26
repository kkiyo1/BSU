import numpy as np
from scipy.optimize import minimize
from models import simulate_system_step


def _rollout_trajectory(u_seq, x_current, n_horizon, u_dim, delta, mu):
    """
    Прогоняет траекторию состояния на горизонте предсказания n_horizon
    для последовательности управлений u_seq формы (n_horizon * u_dim,).
    Возвращает массив состояний формы (n_horizon + 1, n_x) и матрицу управлений (n_horizon, u_dim).
    """
    u_mat = np.asarray(u_seq, dtype=float).reshape(n_horizon, u_dim)
    x_vec = np.asarray(x_current, dtype=float)

    states = np.zeros((n_horizon + 1, x_vec.shape[0]), dtype=float)
    states[0] = x_vec

    x = x_vec.copy()
    for k in range(n_horizon):
        x = simulate_system_step(x, u_mat[k], delta, mu)
        states[k + 1] = x

    return states, u_mat


def cost_function(u_flat, x_current, n_horizon, u_dim, delta, mu, Q, R, P):
    """
    Целевая функция на горизонте предсказания:
    интегральный штраф по состоянию и векторному управлению + терминальный штраф.
    """
    states, u_mat = _rollout_trajectory(u_flat, x_current, n_horizon, u_dim, delta, mu)
    R_mat = np.atleast_2d(np.asarray(R, dtype=float))

    total_cost = 0.0
    for k in range(n_horizon):
        xk = states[k]
        uk = u_mat[k]
        stage_cost = (xk.T @ Q @ xk + uk.T @ R_mat @ uk) * delta
        total_cost += float(stage_cost)

    x_terminal = states[-1]
    terminal_cost = float(x_terminal.T @ P @ x_terminal)
    return total_cost + terminal_cost


def terminal_constraint_fun(u_flat, x_current, n_horizon, u_dim, delta, mu, P, alpha):
    """
    Терминальное условие: x(t + T; t)^T * P * x(t + T; t) <= alpha.
    В формате SLSQP (ineq, >= 0): alpha - x_T^T * P * x_T >= 0.
    """
    states, _ = _rollout_trajectory(u_flat, x_current, n_horizon, u_dim, delta, mu)
    x_terminal = states[-1]
    return float(alpha - (x_terminal.T @ P @ x_terminal))


def solve_mpc_step(x_current, n_horizon, u_dim, delta, mu, Q, R, P, alpha, u_min, u_max):
    """
    Решает задачу оптимального управления на горизонте предсказания
    и возвращает первое управляющее воздействие u(0) формы (u_dim,).
    """
    u_min_vec = np.atleast_1d(np.asarray(u_min, dtype=float))
    u_max_vec = np.atleast_1d(np.asarray(u_max, dtype=float))

    # Начальное приближение: матрица (n_horizon, u_dim), развернутая в 1D-вектор
    u_init = np.zeros((n_horizon, u_dim), dtype=float).ravel()

    # Границы для каждой компоненты вектора управления на каждом шаге горизонта
    bounds = [
        (float(u_min_vec[j]), float(u_max_vec[j]))
        for _ in range(n_horizon)
        for j in range(u_dim)
    ]

    constraints = {
        "type": "ineq",
        "fun": lambda u: terminal_constraint_fun(
            u, x_current, n_horizon, u_dim, delta, mu, P, alpha
        ),
    }

    result = minimize(
        cost_function,
        u_init,
        args=(x_current, n_horizon, u_dim, delta, mu, Q, R, P),
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"maxiter": 150, "disp": False},
    )

    if not result.success:
        print(f"Предупреждение оптимизатора: {result.message}")

    u_opt_mat = result.x.reshape(n_horizon, u_dim)
    return u_opt_mat[0]