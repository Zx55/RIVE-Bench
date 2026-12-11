# Library bay seat lids

Which item rests across the straight seam between the two bench lids?

| Option | Item |
| --- | --- |
| A | Wicker tray |
| B | Red book |
| C | Green notebook |
| D | Blue striped tin |

## Text prototype

A freestanding oak storage bench separates the bookcase aisle from the window bay. A woven seat runner hides the plane of the seam. Its thin selvedge ends at the front and rear lips of the bench, leaving the notch between the lids visible in each vertical lip. Four objects sit on the runner. The bench body has ordinary cabinet panel divisions beneath a continuous rim.

```text
                        WINDOW BAY
             REAR LIP / PHOTO FROM THIS SIDE

bookcase   ┌───────────────┬─────────╎────────────┐
end        │ wicker tray   │         ╎ back tip  │
           │               │      ╱          green│
           │                   ╱            notebook│
           │        ┌───────╱──┐                    │
           │        │ red book │                    │
           │        └──╱───────┘  ┌───────────────┐  │
           │        ╱             │ blue tin      │  │
           └────────╎─────────────┴───────────────┴──┘
                    front tip

             FRONT LIP / PHOTO FROM THIS SIDE
                         MAIN AISLE
```

The deck spans x = 0–2500 mm left to right from the tall bookcase and y = 0–900 mm from the main aisle to the window bay. In the revised geometry, the front and back lips show a 24 mm seam centered at x = 670 and 1270 mm respectively. The cloth reaches both long edges and covers all three candidate seam trajectories.

| Item | Left–right interval (mm) | Front–back interval (mm) | Result |
| --- | ---: | ---: | --- |
| Blue striped tin | 1170–1450 | 105–285 | Entirely to the right |
| Wicker tray | 545–815 | 640–825 | Entirely to the left |
| Red book | 860–1150 | 315–555 | Extends onto both lids |
| Green notebook | 1915–2215 | 450–650 | Entirely to the right |

## Evidence path

The front source shows the front notch through the shallow edge profile and the items' relative footprints. The rear source shows the back notch. The nearby tall bookcase and short chamfered end of the same seat let a solver register the two opposing frames. Connecting the two ends through the cloth places the seam under the red book. The front notch may appear to line up with the wicker tray, and the rear notch may appear to line up with the blue tin. Each choice would cross the seam if that one endpoint were projected straight across the seat.

- Rear source alone allows a matching practical geometry with both seam ends at x = 1270 mm. The tin alone crosses that seam.
- Front source alone allows both ends at x = 670 mm. The wicker tray alone crosses that seam.
- The notebook is a plausible crossed-seam choice if the large right-hand cabinet division is extended into the lid or if the bookcase index is flipped. The division visibly ends at the continuous rim below the lids, and the bookcase end is visible from both directions.

## Camera pool

The front and rear sources approach from opposite long sides, with enough downward angle to place the four footprints and enough upright fascia to see the relevant lid notch. Each notch should terminate at the runner above and at the floor of the lid assembly below. A private revealed-seam shot lifts the textile while preserving the object positions for inspection.

One supplemental low aisle photograph centers on the faux cabinet joint under the notebook. It tempts the solver to transfer that joint to the lid. The uninterrupted upper rim and separate lid band reject the match. An optional end-on window-bay photograph can repeat the item identities and the bench context while concealing both lip notches. The final dress pass adds a paperback shelf with a few empty slots, a reading lamp, a plant on the deep windowsill and loose papers on a nearby study table. These props have no relation to the seam or the four options.

The intended proof uses the two source-bounded seam endpoints to bound a linear interpolation at the front and back of each rectangular footprint. The red book supplies one overlap witness on each panel. Every other item lies entirely on one panel with a generous margin.

## Visual prototype review

The front and rear views each show the runner above a single black notch in the broad lid band. The other lip remains hidden behind the seat plane. The green bookshelf and the rounded bench end reverse sides between the two photos. The tin, tray, book, and notebook have distinct shapes and colors, and their outlines are separate in the view from the bay. The cabinet crop shows two divisions below the uninterrupted upper rim. The end view shows the placement and identities from a third angle while hiding the lid bands. The reveal oracle confirms that the extended endpoints pass across the red book.

The original retained prototype images were compared against CPU renders of both one-endpoint counterworlds. Values count pixels with a maximum channel difference of at least eight on the 0–255 scale. The counts are low and the positions of the retained notch and key edges are stable. The subsequent offset revision and its control audit are recorded in `review.md`.

| Changed hidden endpoint | Retained lip | Retained cabinet crop | Retained end photograph |
| --- | ---: | ---: | ---: |
| Front, 1000 to 1600 mm | 9 / 377400 | 21 / 377400 | 0 / 377400 |
| Rear, 1600 to 1000 mm | 17 / 377400 | 7 / 377400 | 0 / 377400 |

See `rgb-approved`, `control-front-approved`, and `control-rear-approved` for the RGB prototype and retained-view controls.
