# Tracking ships in a harbor

Imagine watching five ships approach a bend in a harbor. Where will each ship be in five minutes? If a ship moves away from its expected path, how can we tell whether it turned or its position report was wrong?

This Python project explores both questions using recorded ship movements and computer simulations.

## Following a ship

Ships send short radio messages through the Automatic Identification System (AIS). Each message gives the tracker a new dot on a map. The tracker uses recent dots to predict where the next one will appear.

<img src="harbor.png" width="560" alt="New York Harbor replay showing a ship’s path and the gap between its predicted and reported positions.">

In this [New York Harbor replay](harbor.html), the ship reports a position about 115 metres from the prediction. The tracker measures the size and direction of that gap. If the gaps keep growing in the same direction, the ship may have changed course.

## Predicting the next five minutes

A simple forecast assumes the ship will keep moving straight at the same speed. Near a bend, it helps to know where other ships have gone before. The project looks for past journeys that match the ship’s position, speed and direction.

<img src="horizons.png" width="560" alt="Average forecast errors increase over five minutes. Using past routes gives smaller errors at every minute.">

In a [three-day New York Harbor study](horizons.md), the straight-line prediction was off by 255 metres on average after five minutes. Using past routes brought that down to 154 metres, an improvement of about 102 metres.

## When the whole group turns

Suppose all five ships suddenly appear 20 metres north of where the tracker expected them. A shared reporting error could explain the jump. Comparing each ship with its neighbors can help the tracker ignore that kind of mistake.

Now imagine all five ships really do turn north together. Each ship still looks just like its neighbors. Will the tracker notice the turn?

<img src="tracking.png" width="560" alt="Comparing ships with their neighbors reduced alerts for both shared reporting errors and real group turns.">

The researchers simulated each situation 500 times so they knew exactly what happened. Comparing each ship with its neighbors cut false alarms for shared reporting errors from 68.6% to 3.6%. It also cut the share of real group turns detected from 49% to 3.6%.

## What an alert means

An alert means the tracker spotted a change worth checking. The reports alone can’t tell us why. The project uses simulations to test possible explanations and recorded journeys to measure forecast accuracy.

The same question comes up on land. A [companion study](change-paper.pdf) asks whether looking at regional unemployment trends helps reveal a change in one county or makes it easier to miss.
