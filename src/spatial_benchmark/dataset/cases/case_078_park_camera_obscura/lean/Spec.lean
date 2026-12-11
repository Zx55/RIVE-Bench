import SpatialProofs

namespace ParkObscura

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

structure Lamp where
  x : Int
  depth : Int
  deriving DecidableEq

structure Band where
  low : Int
  high : Int
  deriving DecidableEq

structure World where
  amber : Lamp
  spot : Int
  opening : Int
  lights : Mark → Lamp
  band : Band

def rayNum (a x d : Int) : Int :=
  a * (d + 2400) - x * 2400

def spotRadiusNum (depth : Int) : Int :=
  8 * (depth + 2400) + 45 * 2400

def calibrates (amber : Lamp) (spot opening : Int) : Prop :=
  (amber.depth + 2400) * opening = amber.depth * spot + 2400 * amber.x

def inBand (w : World) (mark : Mark) : Prop :=
  let l := w.lights mark
  let center := rayNum w.opening l.x l.depth
  let radius := spotRadiusNum l.depth
  w.band.low * l.depth < center - radius ∧ center + radius < w.band.high * l.depth

instance (w : World) (mark : Mark) : Decidable (inBand w mark) := by
  unfold inBand rayNum spotRadiusNum
  infer_instance

structure Evidence where
  amber : Lamp
  spot : Int
  opening : Int
  lights : Mark → Lamp
  band : Band

def near (actual marked : Int) : Prop :=
  marked - 12 ≤ actual ∧ actual ≤ marked + 12

def Admits (e : Evidence) (w : World) : Prop :=
  calibrates e.amber e.spot e.opening ∧ 0 < e.amber.depth ∧
  calibrates w.amber w.spot w.opening ∧ w.amber.depth = e.amber.depth ∧
  near w.amber.x e.amber.x ∧ near w.spot e.spot ∧
  near w.band.low e.band.low ∧ near w.band.high e.band.high ∧
  ∀ choice, (w.lights choice).depth = (e.lights choice).depth ∧
    5000 ≤ (e.lights choice).depth ∧ near (w.lights choice).x (e.lights choice).x

def comfortable (e : Evidence) (mark : Mark) : Prop :=
  let l := e.lights mark
  let center := rayNum e.opening l.x l.depth
  (e.band.low + 76) * l.depth < center ∧ center < (e.band.high - 76) * l.depth

def tooFarLeft (e : Evidence) (mark : Mark) : Prop :=
  let l := e.lights mark
  rayNum e.opening l.x l.depth < (e.band.low - 76) * l.depth

def tooFarRight (e : Evidence) (mark : Mark) : Prop :=
  let l := e.lights mark
  (e.band.high + 76) * l.depth < rayNum e.opening l.x l.depth

instance (e : Evidence) (mark : Mark) : Decidable (comfortable e mark) := by
  unfold comfortable
  infer_instance

instance (e : Evidence) (mark : Mark) : Decidable (tooFarLeft e mark) := by
  unfold tooFarLeft
  infer_instance

instance (e : Evidence) (mark : Mark) : Decidable (tooFarRight e mark) := by
  unfold tooFarRight
  infer_instance

end ParkObscura
