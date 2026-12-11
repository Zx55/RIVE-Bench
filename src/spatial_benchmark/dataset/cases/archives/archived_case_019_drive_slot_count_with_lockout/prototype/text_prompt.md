# 229 · Repeated drum strikes with a synchronized lockout

Which drums give exactly two usable strikes before the drive stops? A strike is usable only in its tray's collection window (including both ends) and while the other drum is more than one marked pitch away from its lockout index. Select all that apply.

- **A.** Drum A
- **B.** Drum B
- **C.** Drum C
- **D.** Drum D

## Private design

Formal outcome AD. The intervention gives BD. Passing a mark, occupying a bay, and the intermediate motion follow the actual encoded mechanism, not a set of sampled poses.

1. Read the fitted rate ratio, repetition period and stop.
2. Lift the two measured starting phases to periodic events in one drive clock.
3. Reject repeated strikes outside the collection window or inside the other drum's moving lockout sector.
4. Count the usable events before the terminal stop.

## Observation/counterworld plan

- **Image 1.** Keyed timing shaft and terminal stop. The seated transmission fixes both synchronous rates and the ring period; the stop bounds the finite number of candidate events. Without it, change only {'v': 1} and obtain BD.
- **Image 2.** Clockwork striker and lockout registers. The two starting phase indices in each keyed drum setup fix the periodic strike and lockout times. Without it, change only {'rA': 4} and obtain D.
- **Image 3.** Tray collection arms on the common drive clock. The independent tray window shows when a strike can reach the receiving tray. Without it, change only {'aC': 6} and obtain ACD.

The supplementary capture shows A spare eight-pin indexing ring on a detached stand with a visibly different center key. Physical identity is distinct from the working hardware. Neutral working metals and station lettering avoid associating a clue hue with the answer.

## Exact shortcut outputs

- ignore periodic lockout gives AB.

Moving the collection boundaries away from usable events preserves the base and private keys. The stop at tick 19 is answer-bearing because D otherwise acquires a third usable strike at tick 53/2, before its updated close at 28.
