import SpatialProofs

namespace BicycleCourt
open SpatialProofs

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

def choices : List Mark := [.a, .b, .c, .d]

structure World where
  far : Bool
  depth : Int
  tip : Int
  bottoms : Mark → Int

def denominator (w : World) : Int := 6400 + w.depth

def bounceZ (w : World) : Int :=
  1400 * denominator w + (w.tip - 1400) * 6400

def reflects (w : World) : Prop :=
  0 < w.depth ∧ 1620 * denominator w < bounceZ w ∧
    bounceZ w < 3580 * denominator w

instance (w : World) : Decidable (reflects w) := by
  unfold reflects
  infer_instance

def sameReflection (w other : World) : Prop :=
  bounceZ w * denominator other = bounceZ other * denominator w

instance (w other : World) : Decidable (sameReflection w other) := by
  unfold sameReflection
  infer_instance

def worldOption (w : World) (sign : Mark) : Prop :=
  w.bottoms sign < w.tip ∧
  choices.all (fun other =>
    decide (w.tip ≤ w.bottoms other ∨ w.bottoms other ≤ w.bottoms sign)) = true

instance (w : World) (sign : Mark) : Decidable (worldOption w sign) := by
  unfold worldOption
  infer_instance

structure PhotoWorld where
  far : Bool
  tip : Int
  bottoms : Mark → Int

structure Evidence where
  far : Bool
  nearTip : Interval
  farTip : Interval
  bottoms : Mark → Interval

def Evidence.tipBand (e : Evidence) : Interval := if e.far then e.farTip else e.nearTip

def Admits (e : Evidence) (w : PhotoWorld) : Prop :=
  w.far = e.far ∧
  (if w.far then e.farTip else e.nearTip).Contains w.tip ∧
  ∀ sign, (e.bottoms sign).Contains (w.bottoms sign)

def option (w : PhotoWorld) (sign : Mark) : Prop :=
  w.bottoms sign < w.tip ∧
  ∀ other, w.bottoms other < w.tip → w.bottoms other ≤ w.bottoms sign

end BicycleCourt
