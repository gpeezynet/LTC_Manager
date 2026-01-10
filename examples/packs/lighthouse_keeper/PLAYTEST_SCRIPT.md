# Lighthouse Keeper - Playtest Script (10-15 min)

## Setup
Start at L01_Keepers_Cottage with ship distance meter at 100% and beacons repaired at 0/3. Storm effects active, wind gusts cycling every 3-5 seconds.

## Step-by-step Run
1. Exit cottage and observe wind timing on the cliff edge; wait for gust lull.
2. Navigate L02_Upper_Cliff_Path during wind lulls; reach first beacon platform.
3. Interact with first beacon to repair it; confirm progress updates to 1/3.
4. Descend to L04_Storm_Shelter and open the door for brief safe zone.
5. Exit shelter and traverse L05_Lower_Rocks with wave splash hazards.
6. Reach L06_Final_Beacon_Point and repair the third beacon.
7. Observe ship passing safely and victory state triggering.

## Expected Outcomes
- Player completes all three beacon repairs in 10-15 minutes
- Ship distance meter creates consistent tension without feeling unfair
- Wind timing feels learnable after first path section
- All interactions function correctly with clear feedback

## Bug Buckets
- Blocker (can't finish slice): beacon won't repair, path impassable, softlock
- Major (loop breaks / meter incorrect): ship meter not updating, beacon count wrong, wind timing broken
- Minor (UI/text): HUD alignment, tooltip typos, particle glitches
