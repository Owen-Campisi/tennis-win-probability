# Tennis Win Probability

Predicts who wins a tennis match using Markov Chain and a Bayesian estimate for each players serves and returns

![Calibration](figures/calibration.png)

## Results
Tested on data from 3,673 matches since 2020, while only using the data from before the match happened

- Brier score: 0.2166. This is the average squared gap between the predicted chance and what happened, so lower is better. Always guessing 50% scores 0.25.
- Picked the winner 64% of the time, compared with 50% for a coin flip.

## How it works
1. It estimates each player's chance of winning a point on serve from their past matches, pulled toward the tour average when there is not much data
2. Then adjusts based on how well the returner returns
3. Then it turns the data into probabilities for a game win, a set win, and a match win.

## Data
Match Charting Project by Tennis Abstract, CC BY-NC-SA 4.0
https://github.com/JeffSackmann/tennis_MatchChartingProject
