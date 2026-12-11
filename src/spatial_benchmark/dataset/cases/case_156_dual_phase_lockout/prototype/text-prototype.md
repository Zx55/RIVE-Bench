# 229 · Independently clocked lockout wheels

> Which drums give exactly two usable strikes before the drive stops? Each striker starts at blue home and fires each time it reaches its brass mark. Count a strike only in its tray's collection window, including both ends, and when both lockout wheels are more than one marked pitch from their own indices. Select all that apply.

A. Drum A · B. Drum B · C. Drum C · D. Drum D.

The striker travels two pitches per drive tick. Both lockout wheels advance three pitches per tick around 16-pitch circles. The striker repeats once per revolution. The rear wheel is positively driven by one of two physical spline seats separated by four pitches. In the alternate it remains the same size and speed and is clocked by −4 pitches relative to the front shaft. Each lockout wheel closes a stop independently. A direct mechanical connection bars an additional firing route even if only one stop is closed. The collection contacts and stop are in the same clock frame, and the drive cannot restart or overrun after the shown terminal catch. No unrecorded strike can slip through the tray or a second chute.

| Drum | First forward striker index | Tray's open interval | Front lockout index | Loose rear reference index | Public usable ticks | Rear −4 usable ticks |
| --- | ---: | --- | ---: | ---: | --- | --- |
| A | 2 | [0,27] | 3 | 15 | 9, 25 | None |
| B | 4 | [0,28] | 10 | 10 | 2, 10, 18, 26 | 10, 26 |
| C | 6 | [0,22] | 9 | 5 | 11 | None |
| D | 8 | [2,46] | 8 | 12 | 12, 28 | 4, 12, 20, 28 |

The physical stop is tick 30. Public **AD**, independent re-clocking **B**. Counting only the front wheel wrongly returns A. The front gate is decisive for A, and the rear gate is independently decisive for D. Ignoring the hard stop also wrongly returns A because D would get a third usable strike at tick 44 during its still-open window.

| Displayed original | What the solver can actually read | Retaining all other originals still permits this exact change |
| --- | --- | --- |
| 1 · Gear train and stop | Tooth count, same positive drive direction, advances per drive tick, and the physical stop at 30. | Move the independent terminal catch to tick 46. D gains a third usable strike. Key A. |
| 2 · Four sets of indexes | Each striker and front lockout mark. The loose rear collars are read relative to a notch on the collars, before mounting on the common shaft. | Use the same window and rear fit but clock A's front wheel to index 7 instead of 3. A then has four usable strikes. Key D. |
| 3 · Unattached spare | An unused receiving cup and idle wheel without code, shaft notch or assembled stop. | No effect. |
| 4 · Tray contacts | Both registered contacts for each actual collection window. Crop out the drive stop and gear seats. | Close D's collection window at 21 instead of 46. D retains only tick 12. Key A. |
| 5 · Fitted rear spline close-up | The actual rear key aligned to the common reference and one unambiguous direction cue. Keep the individual fore/rear index positions, tray contacts and stop out of the crop. | Fit the same indexed collars to the alternative seat at −4. Key B. |

Count teeth and transmission advances as physical detents. Budget ±¼ pitch in the striker-index read, equivalent to ±⅛ tick at the measured rate. Budget ±¼ pitch in the combined relative companion-index read, including the re-clock key. The event-time error adds at most ⅜ pitch at a lockout wheel, giving a total of ±⅝ pitch. Exact accepted distances are at least four pitches, while an unusable lockout contact lies at distance zero. With ±¼ tick on tray and stop edges, the time comparisons have at most ±⅜ tick uncertainty against at least one tick of nominal separation. Every omitted-role counterfactual remains strictly decided under the same uncertainty. The two mechanically possible spline fits share all rate and tray views.

The camera mockup, timing plot and exact fraction-based omission witnesses are archived with the authoring run.
