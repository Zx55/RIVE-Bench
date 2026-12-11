import SpatialProofs

namespace PrintJig

structure Band where
  lo : Int
  hi : Int

abbrev InBand (b : Band) (s x : Int) : Prop :=
  s * b.lo ≤ x ∧ x ≤ s * b.hi

structure Box where
  left : Int
  right : Int
  low : Int
  high : Int

structure Bounds where
  left : Band
  right : Band
  low : Band
  high : Band

def oneMesh (sense : Bool) : Bool := !sense

def through (meshes : Nat) (sense : Bool) : Bool :=
  match meshes with
  | 0 => sense
  | n+1 => oneMesh (through n sense)

structure World where
  inputCCW : Bool
  meshes : Nat
  px : Int
  py : Int
  ux : Int
  uy : Int
  radius : Int
  stopX : Int
  stopY : Int
  pad : Fin 4 → Box

structure Evidence where
  inputCCW : Bool
  meshes : Nat
  px : Band
  py : Band
  ux : Band
  uy : Band
  radius : Band
  stopX : Band
  stopY : Band
  pad : Fin 4 → Bounds

abbrev worldSign (w : World) : Bool :=
  through w.meshes w.inputCCW

abbrev dx (w : World) : Int :=
  if worldSign w then -w.uy else w.uy

abbrev dy (w : World) : Int :=
  if worldSign w then w.ux else -w.ux

abbrev outputX (w : World) : Int := w.px + dx w + w.stopX

abbrev outputY (w : World) : Int := w.py + dy w + w.stopY

abbrev FitsAt (e : Evidence) (s : Int) (w : World) : Prop :=
  w.inputCCW = e.inputCCW ∧ w.meshes = e.meshes ∧
  InBand e.px s w.px ∧ InBand e.py s w.py ∧
  InBand e.ux s w.ux ∧ InBand e.uy s w.uy ∧
  InBand e.radius s w.radius ∧ InBand e.stopX s w.stopX ∧ InBand e.stopY s w.stopY ∧
  ∀ i,
    InBand (e.pad i).left s (w.pad i).left ∧ InBand (e.pad i).right s (w.pad i).right ∧
    InBand (e.pad i).low s (w.pad i).low ∧ InBand (e.pad i).high s (w.pad i).high

abbrev ContainsFace (w : World) (i : Fin 4) : Prop :=
  (w.pad i).left ≤ outputX w - w.radius ∧
  outputX w + w.radius ≤ (w.pad i).right ∧
  (w.pad i).low ≤ outputY w - w.radius ∧
  outputY w + w.radius ≤ (w.pad i).high

abbrev InPad (p : Box) (x y : Int) : Prop :=
  p.left ≤ x ∧ x ≤ p.right ∧ p.low ≤ y ∧ y ≤ p.high

abbrev InCircle (r cx cy x y : Int) : Prop :=
  (x-cx)*(x-cx) + (y-cy)*(y-cy) ≤ r*r

end PrintJig
