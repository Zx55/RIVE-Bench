# Source-only solution · Repeated drum strikes with a synchronized lockout

**Answer.** AD

## Original observations

- **Image 1.** The seated transmission fixes both synchronous rates and the ring period; the stop bounds the finite number of candidate events.
- **Image 2.** The two starting phase indices in each keyed drum setup fix the periodic strike and lockout times.
- **Image 4.** The independent tray window shows when a strike can reach the receiving tray.

## Continuous calculation

1. Read the fitted rate ratio, repetition period and stop.
2. Lift the two measured starting phases to periodic events in one drive clock. Opening and closing ticks belong to the collection window.
3. Reject repeated strikes outside the collection window or inside the other drum's moving lockout sector.
4. Count the usable events before the terminal stop.

| Option | Verdict | Source-derived geometric witness |
| --- | --- | --- |
| A | Pass | Within the tray window, strike ticks 11/2, 10. After companion-wheel lockout, ticks 11/2, 10 remain. |
| B | Fail | Within the tray window, strike ticks 7, 23/2. After companion-wheel lockout, ticks 23/2 remain. |
| C | Fail | Within the tray window, strike ticks 5, 19/2, 14. After companion-wheel lockout, ticks 5, 19/2, 14 remain. |
| D | Pass | Within the tray window, strike ticks 4, 17/2, 13, 35/2. After companion-wheel lockout, ticks 17/2, 35/2 remain. |

Drum C first gives a usable strike at tick 5, strictly after the window opens at 4. Drum D's late usable strike at tick 53/2 lies within its tray window ending at 28 but after the stop at 19. Ignoring the stop admits that third strike and changes the key to A. Ignoring the companion lockout gives AB. The private one-view intervention changes the key to BD.
