"""Monte Carlo simulation of cooperation and betrayal incentives."""

import argparse
import random

import matplotlib.pyplot as plt
import numpy as np

NUM_SIMULATIONS = 1000
TOT_PHASES = 12
NEVER_BETRAYS = TOT_PHASES + 1


def payoff_team(skill, lobby_size):
    """Expected value of cooperation at the current lobby size."""
    success_rate = 0.4
    return max(0, success_rate * (lobby_size - 2) / 50.0 - skill * 0.5)


def payoff_backstab(skill, phase):
    """Expected value of betrayal at the current phase."""
    success_rate = min(1, skill * 0.8)
    value_loot = (phase / TOT_PHASES) * 4.0
    return max(0, success_rate * value_loot - (1 - success_rate))


def run_match(print_stats=False, *, rng=None):
    """Return first profitable betrayal phase, skill, and both payoff trends."""
    if rng is None:
        rng = random

    lobby_sizes = np.linspace(100, 2, TOT_PHASES)
    betray_phase = NEVER_BETRAYS
    skill = rng.random()
    ev_team_trend = []
    ev_backstab_trend = []

    if print_stats:
        print(
            f"{'Phase':<6} | {'Lobby Size':<10} | {'EV(Team)':<10} | "
            f"{'EV(Backstab)':<12} | Action"
        )
        print("-" * 65)

    for phase, current_lobby in enumerate(lobby_sizes, start=1):
        ev_team = payoff_team(skill, current_lobby)
        ev_backstab = payoff_backstab(skill, phase)
        ev_team_trend.append(ev_team)
        ev_backstab_trend.append(ev_backstab)

        action = "COOPERATE"
        if ev_backstab > ev_team:
            action = "BETRAY"
            if betray_phase == NEVER_BETRAYS:
                betray_phase = phase

        if print_stats:
            print(
                f"{phase:<6} | {int(current_lobby):<10} | {ev_team:<10.2f} | "
                f"{ev_backstab:<12.2f} | {action}"
            )

    if print_stats:
        result = "Never" if betray_phase == NEVER_BETRAYS else str(betray_phase)
        print(f"Skill: {skill:.2f}\nFirst betrayal phase: {result}")

    return betray_phase, skill, ev_team_trend, ev_backstab_trend


def run_monte_carlo(num_simulations=NUM_SIMULATIONS, seed=None):
    """Sample independent matches using a reproducible random generator."""
    if num_simulations < 1:
        raise ValueError("num_simulations must be positive")

    rng = random.Random(seed)
    matches = [run_match(rng=rng) for _ in range(num_simulations)]
    betray_phases, skills, team_values, backstab_values = zip(*matches)

    return (
        np.asarray(betray_phases),
        np.asarray(skills),
        np.mean(team_values, axis=0),
        np.mean(backstab_values, axis=0),
    )


def plot_results(betray_phases, skills, avg_team, avg_backstab):
    """Visualize sampled decisions and the average payoff trajectories."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    axes[0].scatter(betray_phases, skills, alpha=0.35, s=12)
    axes[0].set(
        xlabel="First profitable betrayal phase",
        ylabel="Player skill",
        title="Skill and betrayal timing",
        ylim=(0, 1),
        xticks=range(1, NEVER_BETRAYS + 1),
    )
    axes[0].set_xticklabels([str(p) for p in range(1, TOT_PHASES + 1)] + ["Never"])

    phases = np.arange(1, TOT_PHASES + 1)
    axes[1].plot(phases, avg_team, label="Cooperate")
    axes[1].plot(phases, avg_backstab, label="Betray")
    axes[1].set(
        xlabel="Phase",
        ylabel="Mean expected payoff",
        title="Average expected payoffs",
        xticks=phases,
    )
    axes[1].legend()
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulations", type=int, default=NUM_SIMULATIONS)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--output", help="Save the plot to a file, e.g. results.png")
    parser.add_argument("--no-show", action="store_true", help="Do not open a plot window")
    parser.add_argument("--example-match", action="store_true", help="Print one example match")
    args = parser.parse_args()
    if args.simulations < 1:
        parser.error("--simulations must be positive")

    if args.example_match:
        run_match(print_stats=True, rng=random.Random(args.seed))
        print()

    betray_phases, skills, avg_team, avg_backstab = run_monte_carlo(
        args.simulations, args.seed
    )
    betrayed = betray_phases[betray_phases != NEVER_BETRAYS]
    print(f"Matches: {len(betray_phases)}")
    print(f"Betrayal preferred at least once: {len(betrayed) / len(betray_phases):.1%}")
    if len(betrayed):
        print(f"Mean first betrayal phase (among those who betray): {betrayed.mean():.2f}")

    if args.output or not args.no_show:
        fig = plot_results(betray_phases, skills, avg_team, avg_backstab)
        if args.output:
            fig.savefig(args.output, dpi=150)
        if not args.no_show:
            plt.show()
        plt.close(fig)


if __name__ == "__main__":
    main()
