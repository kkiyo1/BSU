import numpy as np
import matplotlib.pyplot as plt

from config import (
    MU,
    DELTA,
    T_HORIZON,
    N_HORIZON,
    U_DIM,
    Q,
    R,
    P,
    ALPHA,
    X0,
    U_MIN,
    U_MAX,
    SIM_STEPS,
)
from models import simulate_system_step
from mpc_controller import solve_mpc_step


def run_simulation():
    """
    Моделирование замкнутой системы с рецессионным горизонтом предсказания T_HORIZON.
    """
    x = X0.copy()
    x_history = [X0.copy()]
    u_history = []

    print(
        f"Запуск MPC: горизонт предсказания T = {T_HORIZON} "
        f"({N_HORIZON} шагов по delta = {DELTA}), размерность управления m = {U_DIM}."
    )

    for step in range(SIM_STEPS):
        u_applied = solve_mpc_step(
            x, N_HORIZON, U_DIM, DELTA, MU, Q, R, P, ALPHA, U_MIN, U_MAX
        )
        u_history.append(u_applied.copy())

        x = simulate_system_step(x, u_applied, DELTA, MU)
        x_history.append(x.copy())

        if np.linalg.norm(x) < 1e-3:
            print(f"Система стабилизировалась за {step + 1} шагов.")
            break

    return np.array(x_history, dtype=float), np.array(u_history, dtype=float)


def _plot_terminal_set_ellipse(ax, P_mat, alpha_val):
    """
    Строит границу множества {x in R^2 : x^T P x = alpha} для двумерного фазового портрета.
    """
    eigvals, eigvecs = np.linalg.eigh(P_mat)
    if np.all(eigvals > 0) and alpha_val > 0:
        theta = np.linspace(0.0, 2.0 * np.pi, 300)
        circle = np.vstack((
            np.sqrt(alpha_val / eigvals[0]) * np.cos(theta),
            np.sqrt(alpha_val / eigvals[1]) * np.sin(theta),
        ))
        ellipse = eigvecs @ circle
        ax.plot(
            ellipse[0],
            ellipse[1],
            "--",
            color="tab:green",
            linewidth=1.5,
            label=r"Граница $\Omega_\alpha: x^T P x = \alpha$",
        )


def plot_results(x_history, u_history):
    """
    Рисует фазовую траекторию на плоскости (x_1, x_2) и компоненты управления u(t).
    """
    fig, (ax_phase, ax_u) = plt.subplots(1, 2, figsize=(13, 6))

    # 1. Фазовая траектория на плоскости (x_1, x_2)
    ax_phase.plot(
        x_history[:, 0],
        x_history[:, 1],
        "-o",
        color="tab:blue",
        markersize=3.5,
        linewidth=1.6,
        label="Фазовая траектория",
    )
    ax_phase.scatter(
        [x_history[0, 0]],
        [x_history[0, 1]],
        color="tab:red",
        s=60,
        zorder=5,
        label=r"Начальное состояние $x_0$",
    )
    ax_phase.scatter(
        [0.0],
        [0.0],
        color="black",
        marker="x",
        s=70,
        zorder=5,
        label="Начало координат (0, 0)",
    )
    _plot_terminal_set_ellipse(ax_phase, P, ALPHA)

    ax_phase.axhline(0.0, color="gray", linewidth=0.8, alpha=0.5)
    ax_phase.axvline(0.0, color="gray", linewidth=0.8, alpha=0.5)
    ax_phase.grid(True)
    ax_phase.set_xlabel(r"$x_1$")
    ax_phase.set_ylabel(r"$x_2$")
    ax_phase.set_title(f"Фазовый портрет (горизонт $T = {T_HORIZON}$)")
    ax_phase.set_aspect("equal", adjustable="box")

    # Легенда строго под левым графиком
    ax_phase.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.16),
        ncol=2,
        frameon=True,
    )

    # 2. Управляющее воздействие u(t)
    time_u = np.arange(len(u_history)) * DELTA
    for j in range(u_history.shape[1]):
        label_u = r"$u(t)$" if u_history.shape[1] == 1 else rf"$u_{j+1}(t)$"
        ax_u.step(time_u, u_history[:, j], where="post", linewidth=1.6, label=label_u)

    ax_u.axhline(float(np.max(U_MAX)), color="gray", linestyle="--", alpha=0.7)
    ax_u.axhline(float(np.min(U_MIN)), color="gray", linestyle="--", alpha=0.7)
    ax_u.grid(True)
    ax_u.set_xlabel("Время $t$")
    ax_u.set_ylabel("Управление")
    ax_u.set_title("Управляющее воздействие")
    ax_u.legend(loc="best")

    fig.subplots_adjust(left=0.07, right=0.97, top=0.90, bottom=0.25, wspace=0.25)
    plt.show()


if __name__ == "__main__":
    x_hist, u_hist = run_simulation()
    plot_results(x_hist, u_hist)