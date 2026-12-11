import Std

namespace ServiceLinkage

inductive Choice where
  | a | b | c | d
  deriving DecidableEq

structure Band where
  lo : Int
  hi : Int

def Encloses (band : Band) (x : Int) : Prop := band.lo ≤ x ∧ x ≤ band.hi

structure Opening where
  x0 : Int
  x1 : Int
  y0 : Int
  y1 : Int

structure Disk where
  x : Int
  y : Int
  r : Int

structure Rig where
  window : Opening
  puck : Choice → Disk

structure OpeningBounds where
  x0 : Band
  x1 : Band
  y0 : Band
  y1 : Band

structure DiskBounds where
  x : Band
  y : Band
  r : Band

structure Evidence where
  window : OpeningBounds
  puck : Choice → DiskBounds

def OpeningEnclosed (e : OpeningBounds) (w : Opening) : Prop :=
  Encloses e.x0 w.x0 ∧ Encloses e.x1 w.x1 ∧ Encloses e.y0 w.y0 ∧ Encloses e.y1 w.y1

def DiskEnclosed (e : DiskBounds) (d : Disk) : Prop :=
  Encloses e.x d.x ∧ Encloses e.y d.y ∧ Encloses e.r d.r ∧ 0 ≤ d.r

def Admissible (e : Evidence) (w : Rig) : Prop :=
  OpeningEnclosed e.window w.window ∧ ∀ p, DiskEnclosed (e.puck p) (w.puck p)

def InOpening (w : Opening) (x y : Int) : Prop :=
  w.x0 ≤ x ∧ x ≤ w.x1 ∧ w.y0 ≤ y ∧ y ≤ w.y1

def sq (x : Int) : Int := x*x

def Contact (w : Rig) (p : Choice) : Prop :=
  let d := w.puck p
  ∃ x y : Int, InOpening w.window x y ∧ sq (x-d.x) + sq (y-d.y) ≤ sq d.r

def HitCert (e : Evidence) (p : Choice) (dx dy : Int) : Prop :=
  let d := e.puck p
  e.window.x0.hi ≤ d.x.lo + dx ∧ d.x.hi + dx ≤ e.window.x1.lo ∧
  e.window.y0.hi ≤ d.y.lo + dy ∧ d.y.hi + dy ≤ e.window.y1.lo ∧
  0 ≤ d.r.lo ∧ sq dx + sq dy ≤ sq d.r.lo

def MissCert (e : Evidence) (p : Choice) : Prop :=
  let d := e.puck p
  d.x.hi + d.r.hi < e.window.x0.lo ∨ e.window.x1.hi < d.x.lo - d.r.hi ∨
  d.y.hi + d.r.hi < e.window.y0.lo ∨ e.window.y1.hi < d.y.lo - d.r.hi

def LinkXBracket (l r d scale : Int) (x : Band) : Prop :=
  0 < d ∧ x.lo * (2*d) ≤ scale * (l*l - r*r + d*d) ∧
    scale * (l*l - r*r + d*d) ≤ x.hi * (2*d)

def LinkYBracket (l r d scale : Int) (absY : Band) : Prop :=
  let numerator := scale * (l*l - r*r + d*d)
  let heightSq := sq (2*d*scale*l) - sq numerator
  0 ≤ absY.lo ∧ sq (absY.lo*(2*d)) ≤ heightSq ∧ heightSq ≤ sq (absY.hi*(2*d))

end ServiceLinkage
