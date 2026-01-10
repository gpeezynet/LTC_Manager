# Floodrun Ã¢â‚¬â€ Playtest Script (10Ã¢â‚¬â€œ15 min)

## Setup
Start at L01 with flood meter at 0 and deliveries at 0/3; door, deliver, and obstacle interactions enabled.

## Step-by-step Run
1. Run to the first cabin at L05 via L02 and L03, open the door, and deliver supplies.
2. Trigger the rising water and take the detour at L04; use the obstacle interaction.
3. Reach the second cabin and deliver; confirm progress updates to 2/3.
4. Push to the upper cabin, open the door, and deliver the final kit.
5. Reach A_SLICE_END and verify success triggers before flood meter max.

## Expected Outcomes
- Player completes three deliveries in 10-15 minutes; flood meter rises steadily and affects route safety; all interactions function.

## Bug Buckets
- Blocker (canÃ¢â‚¬â„¢t finish slice)
- Major (loop breaks / meter incorrect)
- Minor (UI/text)
