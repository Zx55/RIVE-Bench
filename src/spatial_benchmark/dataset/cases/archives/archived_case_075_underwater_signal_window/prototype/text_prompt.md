# Underwater signal window

**Question.** Which emitter can send the beam through the marked window in the tank floor? Test one emitter at a time. Use ray optics with air index 1 and water index 4/3.

**Options.** Emitter A through D. Intended tags are illumination, position alignment and refraction. Four mounted emitters share height 4 above the measured horizontal waterline, all pointing along a 3-across/4-down jig. Their run-axis centers are 0, -4, 3, -9. The tank floor is eight units below the waterline in base and sixteen in twin. Its sensor slot spans [6,9]. The tank is wide enough for all expected ray paths.

**Views.** Cutaway of emitters mounted to one rail and the 3/4 slope witness. Separate gauge at actual tank walls and measured waterline. Dry floor survey registered to the same horizontal datum with explicit waterline state. The spare lens rack is distinguished by its curved lens and power disconnected. A few unused surface floats provide clutter without blocking incidence.

**Check.** Air traverse is 3. Transmitted sine is 9/20, tangent is 9/sqrt(319). Run x=xEmitter+3+9d/sqrt(319), with d=8 or16. A passes in base, B in twin. The nearest true aperture boundary is a full unit away. Lean uses signed comparisons and exact squares, not a floating-point approximation.
