import SpatialProofs

namespace Scenery

open SpatialProofs (Interval)

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

structure Rack where
  red : Int
  ochre : Int
  blue : Int
  block : Int

abbrev Valid (r : Rack) : Prop :=
  -1 ≤ r.block ∧ r.block ≤ 1 ∧
  r.block ≤ r.red ∧ r.red ≤ r.block + 2 ∧
  r.block ≤ r.ochre ∧ r.ochre ≤ r.block + 2 ∧
  r.block ≤ r.blue ∧ r.blue ≤ r.block + 2 ∧
  r.red ≠ r.ochre ∧ r.ochre ≠ r.blue ∧ r.red ≠ r.blue

abbrev First (r : Rack) (redNear : Bool) : Prop :=
  if redNear then r.red < r.ochre else r.ochre < r.red

abbrev Second (r : Rack) (ochreNear : Bool) : Prop :=
  if ochreNear then r.ochre < r.blue else r.blue < r.ochre

structure Direction where
  run : Int
  rise : Int

structure ExactWorld where
  rack : Rack
  strip : Mark → Direction

-- Squared sine of the angle, with a common positive socket normalization omitted.
abbrev numerator (w : ExactWorld) (m : Mark) : Int :=
  let s := w.strip m
  let cross := 2 * s.rise - s.run * (w.rack.blue - w.rack.red)
  cross * cross

abbrev denominator (w : ExactWorld) (m : Mark) : Int :=
  let s := w.strip m
  s.run * s.run + s.rise * s.rise

abbrev Parallel (w : ExactWorld) (m : Mark) : Prop := numerator w m = 0

abbrev Better (w : ExactWorld) (p q : Mark) : Prop :=
  p = q ∨ numerator w p * denominator w q < numerator w q * denominator w p

abbrev ExactOption (w : ExactWorld) (p : Mark) : Prop :=
  Better w p .a ∧ Better w p .b ∧ Better w p .c ∧ Better w p .d

structure Evidence where
  frontToBack : Bool
  stripAngle : Mark → Interval

structure SourceWorld where
  rack : Rack
  stripAngle : Mark → Int

-- Source worlds use the two-pitch end configurations proved from the images.
abbrev socketAngle (w : SourceWorld) : Int := 22500 * (w.rack.blue - w.rack.red)
abbrev targetAngle (b : Evidence) : Int := if b.frontToBack then 45000 else -45000

structure Admissible (b : Evidence) (w : SourceWorld) : Prop where
  valid : Valid w.rack
  first : First w.rack b.frontToBack
  second : Second w.rack b.frontToBack
  bands : ∀ p, (b.stripAngle p).Contains (w.stripAngle p)

-- All directions are unoriented. Angles are in thousandths of a degree.
abbrev distance (a b : Int) : Int :=
  let d := max (a - b) (b - a)
  min d (180000 - d)

abbrev SourceOption (w : SourceWorld) (p : Mark) : Prop :=
  ∀ q, q ≠ p → distance (socketAngle w) (w.stripAngle p) < distance (socketAngle w) (w.stripAngle q)

abbrev Close (b : Evidence) (p : Mark) : Prop :=
  targetAngle b - 9000 < (b.stripAngle p).lo ∧
  (b.stripAngle p).hi < targetAngle b + 9000

abbrev Far (b : Evidence) (p : Mark) : Prop :=
  (targetAngle b + 9000 ≤ (b.stripAngle p).lo ∧ (b.stripAngle p).hi ≤ targetAngle b + 171000) ∨
  (targetAngle b - 171000 ≤ (b.stripAngle p).lo ∧ (b.stripAngle p).hi ≤ targetAngle b - 9000)

end Scenery
