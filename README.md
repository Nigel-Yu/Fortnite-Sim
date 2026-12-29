# Fortnite-Sim

A Python Monte Carlo simulation exploring the incentives to cooperate or betray an ally in a simplified battle royale setting. Created as the final project for a Columbia summer course on game theory.

## Research question

How do player skill and the progression of a match affect when betrayal becomes more beneficial than continued cooperation?

The simulation compares the expected payoff of the two actions at each of 12 phases. It samples player skill uniformly between 0 and 1 and assumes that lobby size decreases linearly from 100 players to 2.

## Model

For skill s, lobby size n, and phase p:

- Cooperation payoff: max(0, 0.4 × (n − 2) / 50 − 0.5 × s).
- Betrayal payoff: max(0, q × (4p / 12) − (1 − q)), where q = min(1, 0.8 × s).

Cooperation becomes less valuable as the lobby shrinks. The betrayal payoff grows with the phase and the player's skill. When betrayal's expected payoff strictly exceeds cooperation's, the model records the first phase at which betrayal is preferred. Ties favor cooperation.

## Running the simulation

Requires Python 3 with NumPy and Matplotlib.

```bash
python -m pip install -r requirements.txt
python main.py
```

Run a reproducible experiment using 1,000 simulated matches:

```bash
python main.py --simulations 1000 --seed 42
```

To print an example match and save the plots without opening a window:

```bash
python main.py --seed 42 --example-match --output results.png --no-show
```

The program reports the proportion of simulated players for whom betrayal is preferred, and the mean first betrayal phase among those players. The plots show:

- Player skill against the first phase at which betrayal is preferred, with a separate category for players who never prefer betrayal.
- Mean expected payoff for each action at every phase.

With 1,000 matches and seed 42, the model reports that 76.2% of simulated players prefer betrayal at least once. Among those players, the mean first betrayal phase is 5.44. These are sample results from the model, not measured Fortnite statistics.

## Assumptions and limitations

This is an illustrative model, inspired by Fortnite. The payoff constants are assumptions and have not been calibrated to real gameplay data. Player skill remains constant within a match, lobby size follows a predetermined schedule, and the two actions are evaluated independently at each phase. The model does not simulate a full strategic interaction between multiple players or solve for a Nash equilibrium. The results describe the incentives under the stated assumptions.

## Tests

```bash
python -m unittest discover -s tests
```
