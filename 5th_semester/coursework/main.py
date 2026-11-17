import numpy as np
import matplotlib.pyplot as plt

from config import MU, DELTA, T, N, Q, R, P, ALPHA, X0, U_MIN, U_MAX, SIM_STEPS
from models import simulate_system_step
from mpc_controller import solve_mpc_step

def run_simulation():
    x = X0.copy()
    X_history = [X0.copy()]
    U_history = []

    print("Запуск MPC симуляции...")
    for step in range(SIM_STEPS):
        # Вычисляем оптимальное управление на текущем шаге
        u_applied = solve_mpc_step(x, N, DELTA, MU, Q, R, P, ALPHA, U_MIN, U_MAX)
        U_history.append(u_applied)
        
        # Шаг системы вперед
        x = simulate_system_step(x, u_applied, DELTA, MU)
        X_history.append(x.copy())
        
        # Условие сходимости к началу координат
        if np.linalg.norm(x) < 1e-3:
            print(f"Система успешно стабилизировалась за {step + 1} шагов.")
            break

    return np.array(X_history), np.array(U_history)


def plot_results(X_history, U_history):
    time_vec = np.arange(len(X_history)) * DELTA
    time_u = np.arange(len(U_history)) * DELTA

    plt.figure(figsize=(10, 7))

    # График состояний
    plt.subplot(2, 1, 1)
    plt.plot(time_vec, X_history[:, 0], 'r-', label='$x_1(t)$', linewidth=1.5)
    plt.plot(time_vec, X_history[:, 1], 'b-', label='$x_2(t)$', linewidth=1.5)
    plt.grid(True)
    plt.xlabel('Время')
    plt.ylabel('Состояния')
    plt.legend()
    plt.title('Траектории состояний замкнутой системы (Modular MPC)')

    # График управления
    plt.subplot(2, 1, 2)
    plt.step(time_u, U_history, where='post', color='k', linewidth=1.5, label='$u(t)$')
    plt.axhline(U_MIN, color='gray', linestyle='--', alpha=0.7)
    plt.axhline(U_MAX, color='gray', linestyle='--', alpha=0.7)
    plt.grid(True)
    plt.xlabel('Время')
    plt.ylabel('Управление $u(t)$')
    plt.legend()
    plt.title('Управляющее воздействие')

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    X_hist, U_hist = run_simulation()
    plot_results(X_hist, U_hist)