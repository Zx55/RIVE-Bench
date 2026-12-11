# Arc-layout trolley shortcut revision

The revised four-image packet keeps the original trolley, camera order, question, options, and answer **A and D**. The only scene change moves floor disc C from (1.80, 0.86) m to (1.80, 1.08) m in the signed floor frame. The earlier evaluated packet remains in its own directory. Its manifest digest is `356ce9c57e840f33aa1dced9bbb98b107ae7960ad3beff9c64877f3454662c4f`. The new digest is `b7c34038502af45894babd8f97339b636a411301adb6c20999d6cf7fb43283ac`. Revised originals (`checked-production/release/item.json`) · Revised contact sheet (`production-contact.jpg`) · Earlier originals (`../checked-production/release/item.json`)

## Challenge to both translation shortcuts

The original result accidentally agreed with moving down on the page in both photographs, despite the second overhead crop being rotated by 180°. It selected AD without resolving the trolley's rotation. The revised Image 4 shows C and D with comparable outboard offsets and with both discs visibly below their pins on the page. In the registered floor they are both north of their pins. The sideways velocity of C points inboard, while the sideways velocity of D points outboard. C therefore recedes and D approaches. Drawing a separate downwards translation in each image yields **ACD**. Translating the trolley south in the common registered plan yields **A**. Checked geometric counterexample (`shortcut-counterexample.json`)

| Pin | Disc minus pin Y, mm | Signed approach bound, mm² |
| --- | ---: | ---: |
| A | -954 to -835 | 670,184 to 2,425,938 |
| B | 541 to 656 | -1,990,470 to -507,754 |
| C | 59 to 181 | -1,108,907 to -202,503 |
| D | 53 to 168 | 128,236 to 1,036,219 |

Both fixed-axle slopes, the common turned plan frame and the handle direction are independently read from the unchanged physical cues. The strict margin for C improved from 39,633 mm² to 202,503 mm². For the revised floor-joint fit, one Image 4 junction was dropped because the shifted disc now overlaps it. Six unobstructed floor intersections remain in that crop. The revised source theorem checks the two shortcut outputs for every admissible signed Y reading. It also checks all four physical option verdicts separately. Source marks (`staged/case_044_arc_layout_trolley/verification/source_marks.json`) · Lean receipt (`checked-production/proofs/receipt.json`) · Earlier metrology and geometry (`../production-review.md`)

## Evidence preservation

The revised base and alternate scenes were rendered through CPU Cycles. Separate captures of all four omission worlds retain the four role-specific interventions. The cross-revision comparison finds no geometric cues changed outside Image 4, with any one-level channel rounding recorded per view. The hull, wheels, handle, registered rivets, and lighting are unchanged. Pixel comparison (`shortcut-counterexample.json`) · Decoded omission receipts (`production-audit.json`)

| Omitted image | Rival answer | Differences within retained images |
| --- | --- | --- |
| 1 | C, D | 18 pixel changes of at most one channel level in Image 3 |
| 2 | D | 23 pixel changes of at most one channel level in Image 3 |
| 3 | A, B | 109 pixel changes of at most one channel level in Image 4 |
| 4 | A, C, D | 13 pixel changes of at most one channel level in Image 3 |

Lean 4.19 checks 29 audited theorems, including the nonvacuity witness, the two source-level shortcut counterexamples, and the four feasible omission worlds. The staged configuration emits the same checked Lean instance bytes. The evidence profile remains 225. Staged case (`staged/case_044_arc_layout_trolley`) · Package reproduction (`package-reproduction/receipt.json`) · Evaluation input (`eval-board.json`)
