# Lighthouse Keeper - Slice Spec (Vertical Slice Contract)

## Slice Goal
Prove the wind-timing traversal loop and beacon repair flow feel tense and satisfying within a 10-15 minute coastal run.

## Start / End
- Start: Lighthouse keeper's cottage at the cliff top with storm beginning, ship visible on horizon.
- End: Third beacon repaired and ship safely passing the rocks, player returns to cottage.

## Objectives (Player-facing)
Reach and repair three signal beacons along the coastal path before the approaching ship hits the rocks.

## Pressure System (one)
Ship distance meter showing how close the vessel is to the rocks - decreases over time and faster during player hesitation.

## Progress Metric (one)
Beacons repaired (0/3).

## Fail States
Ship reaches the rocks before all three beacons are repaired (ship distance meter depletes).

## In / Out of Scope
### In
- Linear coastal path with 6 locations connecting cottage to third beacon
- Wind gust timing mechanic (wait for lull, then move)
- 4 interactions: repair beacon (x3), open storm shelter door (x1)
- Ship distance pressure meter
### Out
- Economy, vendors, skill trees, crafting systems
- Open world streaming
- Multiplayer
