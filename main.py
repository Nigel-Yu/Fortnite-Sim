import numpy as np
import matplotlib.pyplot as plt
import random as ran
import pandas as pd

NUM_SIMULATIONS = 1000
TOT_PHASES = 12

def payoff_team(skill, lobby_size):
  success_rate = 0.4
  return max(0, success_rate * (lobby_size - 2) / 50.0 - skill * 0.5) # higher skill makes teaming less valuable

def payoff_backstab(skill, phase):
  success_rate = min(1, skill * 0.8) # higher skill makes it easier to backstab
  value_loot = (phase / TOT_PHASES) * 4.0
  return max(0, success_rate * value_loot - (1 - success_rate))

def run_match(print_stats=False):
  phase = 1
  lobby_size = np.linspace(100, 2, TOT_PHASES)
  betray_phase = -1 # first phase where betraying is more rational
  skill = ran.random()
  ev_team_trend = []
  ev_backstab_trend = []

  if (print_stats):
    print(
        f"{'Phase':<6} | {'Lobby Size':<10} | {'EV(Team)':<10} | {'EV(Backstab)':<12} | {'Action'}"
    )
    print("-" * 60)

  for current_lobby in lobby_size:
    ev_team = payoff_team(skill, current_lobby)  # Evaluates global state
    ev_team_trend.append(ev_team)
    ev_backstab = payoff_backstab(skill, phase)  # Evaluates global state
    ev_backstab_trend.append(ev_backstab)

    action = "COOPERATE"
    if ev_backstab > ev_team:
      action = "BETRAY"
      if betray_phase == -1:
        betray_phase = phase

    if (print_stats):
      print(
          f"{phase:<6} | {int(lobby_size):<10} | {ev_team:<10.2f} | {ev_backstab:<12.2f} | {action}"
      )

    phase += 1  # Increment global phase
  if betray_phase == -1: # never betrays
    betray_phase = phase 

  if (print_stats): print(f"Skill: {skill:.2f}\n" + "Betray Phase:", betray_phase)
  return betray_phase, skill, ev_team_trend, ev_backstab_trend

def run_monte_carlo():
  betray_phase_list = []
  skill_list = []
  ev_team_list = []
  ev_backstab_list = []
  for _ in range(NUM_SIMULATIONS):
    data = run_match()
    betray_phase_list.append(data[0])
    skill_list.append(data[1])
    ev_team_list.append(data[2])
    ev_backstab_list.append(data[3])

  team_sims = np.array(ev_team_list)
  backstab_sims = np.array(ev_backstab_list)
  avg_team_sims = np.mean(team_sims, axis=0)
  avg_backstab_sims = np.mean(backstab_sims, axis=0)

  df = pd.DataFrame({"EV_team": avg_team_sims, "EV_backstab": avg_backstab_sims})
  slope, intercept = np.polyfit(df["EV_team"], df["EV_backstab"], 1)
  x_line = np.linspace(df["EV_team"].min(), df["EV_team"].max(), 100)
  y_line = slope * x_line + intercept

  # Plot
  plt.figure(figsize=(8, 6))
  # plt.scatter(
  #     df["EV_team"], df["EV_backstab"], alpha=0.6, label="Averaged Points"
  # )

  print(sum(betray_phase_list)/len(betray_phase_list))
  plt.scatter(betray_phase_list, skill_list)
  plt.show()

if __name__ == "__main__":
  run_monte_carlo()