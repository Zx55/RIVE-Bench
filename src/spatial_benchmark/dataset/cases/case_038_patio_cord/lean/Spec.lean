import SpatialProofs

namespace CordPatio

structure Vec where
  x : Int
  y : Int
  deriving DecidableEq

structure Bounds where
  lower : Int
  upper : Int

structure Patch where
  x : Bounds
  y : Bounds

structure World where
  post : Vec
  shift : Vec
  low : Vec
  high : Vec
  tile : Fin 4 → Vec

structure Observed where
  foot : Patch
  cap : Patch
  lowShadow : Patch
  highShadow : Patch
  tile : Fin 4 → Vec

abbrev projected (p s : Vec) (height : Int) : Vec :=
  ⟨p.x + height * s.x, p.y + height * s.y⟩

abbrev scaleVec (s : Int) (p : Vec) : Vec := ⟨s*p.x, s*p.y⟩

abbrev contains (area : Patch) (s : Int) (p : Vec) : Prop :=
  (s * area.x.lower ≤ p.x ∧ p.x ≤ s * area.x.upper) ∧
  (s * area.y.lower ≤ p.y ∧ p.y ≤ s * area.y.upper)

abbrev FitsAt (e : Observed) (s : Int) (w : World) : Prop :=
  contains e.foot s w.post ∧
  contains e.cap s (projected w.post w.shift 2) ∧
  contains e.lowShadow s (projected w.low w.shift 3) ∧
  contains e.highShadow s (projected w.high w.shift 5) ∧
  ∀ j : Fin 4, w.tile j = scaleVec s (e.tile j)

abbrev mix (d n a b : Int) : Int := (d-n)*a + n*b

abbrev StrictAxis (d n edge scale a b : Int) : Prop :=
  d * edge < mix d n a b ∧ mix d n a b < d * (edge + 1000*scale)

abbrev Above (scale : Int) (w : World) (i : Fin 4) : Prop :=
  ∃ d n : Int, (0 < n ∧ n < d) ∧
    StrictAxis d n (w.tile i).x scale w.low.x w.high.x ∧
    StrictAxis d n (w.tile i).y scale w.low.y w.high.y

end CordPatio
