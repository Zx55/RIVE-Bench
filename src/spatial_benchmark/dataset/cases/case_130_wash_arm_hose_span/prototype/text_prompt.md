# 180 · Wash-arm hose span

**Question.** Swing the wash arm from one stop to the other. At which marked wall hookups would the hose stay slack throughout the swing? Compare its usable length with the direct span between the two ends. Select all that apply. One or more may be correct.

**Options.** A Hookup A, B Hookup B, C Hookup C, D Hookup D.

**Hidden state and query.** Read the keyed arm's horizontal sweep, then register the hook chart to the common support bolt and establish usable hose length from a separately parked straight hose. The arm runs from east to north around $(0,0)$ at radius 12. Fixed hookups lie in the arm-tip plane at A=(-12,-12), B=(-10,-17), C=(12,-12), D=(0,-19). With length 28, the continuous maximum spans are approximately 28.97, 31.72, 26.83 and 31.00, giving **C**. A's two stop spans are both about 26.83, so endpoint-only gives AC. C would fail on a full turn but survives the actual quadrant, so treating a quarter swing as a full circle gives no valid hookup. Moving the separate hose length to 30 changes the answer to **AC**. The smallest deciding nominal slack/deficit is about one length pitch. Use visibly integer pitch spacing independent of direct estimation in centimeters.

**Views.** Image 1 shows the installed pivot, arm tip and two stop directions on a keyed plate. Image 2 shows the four distinct physical wall hookups and hints to match the common bolt/datum frame. The hooks and arm-tip travel are in the same working plane. Image 3 places the working keyed hose straight along a measurement rail with both connectors visible. An adjacent retired hose coil has a different connector lug and cannot constrain working length.

**Lean route.** A hookup whose coordinates are both nonpositive admits its opposite radial direction somewhere on the swept quadrant, so the extremum is $R+sqrt{u^2+v^2}$. A positive coordinate pushes that worst direction outside the allowed quadrant, so take the larger squared endpoint span. Read $R,L,u,v$ as signed pitch cells from exact RGB. Verify both branches with integer squares. The source packet never shows the moving tip and a selected connected hose at the critical phase.
