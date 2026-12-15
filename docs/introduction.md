# Did the vessel really turn?

Imagine five ships approaching a bend in a harbor. All five turn left. Now imagine they keep going straight, but a positioning error shifts all five dots on the map.

In both cases, the ships appear to move together. **Can we use nearby ships to filter out a bad position report without missing a real turn?** That is the main question behind this project.

## How the tracker works

Ships send position reports through the Automatic Identification System (AIS). The tracker uses a ship’s recent reports to predict where it will be next. When the next report arrives, the tracker measures how far the reported position is from the prediction and in which direction.

<img src="harbor.png" width="600" alt="New York Harbor replay showing a ship’s route and the distance between its predicted and reported positions.">

In this [New York Harbor replay](harbor.html), the reported position is about 115 metres from the prediction. That gap is a reason to look closer. A turn, a change in speed or a bad position report could explain it.

## How nearby ships can help

Suppose a report places one ship 20 metres farther north than expected. If four nearby ships also appear 20 metres too far north, a shared reporting error is one possible explanation.

The project tested a simple adjustment. They took the average prediction error of the four nearby ships and subtracted it from the error of the ship under study. In this example, the difference falls to zero.

The same calculation can hide a real turn. If every ship turns together, their prediction errors can be nearly identical.

## What the experiment showed

The first experiment simulated five ships so the researchers knew exactly when a ship turned and when a report was wrong. Each situation ran 500 times. The chart shows how often each method raised an alert within six reports.

<img src="tracking.png" width="640" alt="In the pilot, using nearby ships reduced alerts for a shared position error from 68.6% to 3.6%. Alerts for a real group turn also fell, from 49% to 3.6%.">

Read the rows for **Shared position error** and **All vessels turn** together. In the first row, fewer alerts mean fewer false alarms. In the second, fewer alerts mean more missed turns.

## What happens if we keep both signals?

In a [later experiment](rolling-context.md), the researchers kept both the ship’s own error history and its difference from the group. They set each method to allow about one new false alert per ten hours of steady travel.

When ships shared a lot of measurement noise, nearby ships helped the tracker detect a ship turning alone. But the tracker could still flag the wrong ship. In one test, four neighbors turned together. A method that checked the target ship’s own movement raised an alert in about 12% of trials when the target kept going straight. It raised an alert in only 6% when the target turned with them.

## Why this matters

An analyst needs to know which ship changed course. A low false alarm rate during steady travel tells us little about what happens when the surrounding traffic changes.

The project also studies a similar question with simulated county unemployment data. Can a regional trend help identify a change in one county, or can it hide a local change?

The harbor replay uses historical AIS reports. The detection rates above come from simulations. To measure performance in actual traffic, the researchers still need independent records of when vessels maneuvered.

[Read the working paper](change-paper.pdf) · [Explore the experiments](research.md) · [Run the project](../README.md)
