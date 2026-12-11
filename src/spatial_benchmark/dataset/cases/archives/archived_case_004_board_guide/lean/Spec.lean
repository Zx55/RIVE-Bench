import SpatialProofs

namespace BoardGuide

structure Band where
  lo : Int
  hi : Int

abbrev Contains (b : Band) (s value : Int) : Prop :=
  s*b.lo ≤ value ∧ value ≤ s*b.hi

structure Seat where
  teal : Fin 3
  walnut : Fin 3
  beech : Fin 3

abbrev Distinct (p : Seat) : Prop :=
  p.teal ≠ p.walnut ∧ p.teal ≠ p.beech ∧ p.walnut ≠ p.beech

abbrev LeftCue (p : Seat) (shortFront : Bool) : Prop :=
  if shortFront then p.teal.val < p.walnut.val else p.walnut.val < p.teal.val

abbrev RightCue (p : Seat) (shortFront : Bool) : Prop :=
  if shortFront then p.beech.val < p.walnut.val else p.walnut.val < p.beech.val

structure World where
  seat : Seat
  pinX : Int
  pinY : Int
  dimpleX : Fin 3 → Int
  dimpleY : Fin 3 → Int
  firstFace : Int
  secondFace : Int
  lower : Fin 4 → Int
  upper : Fin 4 → Int

structure Observed where
  leftShortFront : Bool
  rightShortFront : Bool
  pinX : Band
  pinY : Band
  dimpleX : Fin 3 → Band
  dimpleY : Fin 3 → Band
  firstFace : Band
  secondFace : Band
  lower : Fin 4 → Band
  upper : Fin 4 → Band

abbrev FitsAt (e : Observed) (s : Int) (w : World) : Prop :=
  Distinct w.seat ∧ LeftCue w.seat e.leftShortFront ∧ RightCue w.seat e.rightShortFront ∧
  Contains e.pinX s w.pinX ∧ Contains e.pinY s w.pinY ∧
  (∀ j, Contains (e.dimpleX j) s (w.dimpleX j) ∧ Contains (e.dimpleY j) s (w.dimpleY j)) ∧
  Contains e.firstFace s w.firstFace ∧ Contains e.secondFace s w.secondFace ∧
  (∀ i, Contains (e.lower i) s (w.lower i)) ∧ (∀ i, Contains (e.upper i) s (w.upper i))

abbrev SameMarks (a b : World) : Prop :=
  a.pinX = b.pinX ∧ a.pinY = b.pinY ∧
  ∀ j, a.dimpleX j = b.dimpleX j ∧ a.dimpleY j = b.dimpleY j

abbrev SameGuide (a b : World) : Prop :=
  a.firstFace = b.firstFace ∧ a.secondFace = b.secondFace ∧
  ∀ j, a.lower j = b.lower j ∧ a.upper j = b.upper j

abbrev run (w : World) : Int := w.dimpleX w.seat.walnut - w.pinX

abbrev rise (w : World) : Int := w.dimpleY w.seat.walnut - w.pinY

abbrev height (w : World) (x : Int) : Int :=
  run w * w.pinY + (x - w.pinX) * rise w

abbrev OpenAt (w : World) (x : Int) (i : Fin 4) : Prop :=
  run w * w.lower i < height w x ∧ height w x < run w * w.upper i

abbrev BothFaces (w : World) (i : Fin 4) : Prop :=
  OpenAt w w.firstFace i ∧ OpenAt w w.secondFace i

abbrev Traverses (w : World) (i : Fin 4) : Prop :=
  ∀ x : Int, w.firstFace ≤ x → x ≤ w.secondFace → OpenAt w x i

end BoardGuide
