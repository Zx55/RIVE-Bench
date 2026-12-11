import SpatialProofs

namespace PatternBalance

structure Band where
  lo : Int
  hi : Int

def Band.fit (b : Band) (s x : Int) : Prop :=
  b.lo*s ≤ x ∧ x ≤ b.hi*s

instance (b : Band) (s x : Int) : Decidable (b.fit s x) := by
  unfold Band.fit
  infer_instance

structure Point (α : Type) where
  x : α
  y : α

structure Prism (α : Type) where
  lx : α
  hx : α
  ly : α
  hy : α
  depth : α

structure Triangle (α : Type) where
  a : Point α
  b : Point α
  c : Point α

structure Layout (α : Type) where
  outer : Prism α
  jade : Prism α
  inset : Prism α
  amber : Prism α
  stands : Fin 4 → Triangle α
  plumb : α

structure World where
  scale : Int
  body : Layout Int

def Prism.fit (e : Prism Band) (w : Prism Int) (s : Int) : Prop :=
  e.lx.fit s w.lx ∧ e.hx.fit s w.hx ∧ e.ly.fit s w.ly ∧ e.hy.fit s w.hy ∧ e.depth.fit s w.depth

instance (e : Prism Band) (w : Prism Int) (s : Int) : Decidable (e.fit w s) := by
  unfold Prism.fit
  infer_instance

def Point.fit (e : Point Band) (w : Point Int) (s : Int) : Prop :=
  e.x.fit s w.x ∧ e.y.fit s w.y

instance (e : Point Band) (w : Point Int) (s : Int) : Decidable (e.fit w s) := by
  unfold Point.fit
  infer_instance

def Triangle.fit (e : Triangle Band) (w : Triangle Int) (s : Int) : Prop :=
  e.a.fit w.a s ∧ e.b.fit w.b s ∧ e.c.fit w.c s

instance (e : Triangle Band) (w : Triangle Int) (s : Int) : Decidable (e.fit w s) := by
  unfold Triangle.fit
  infer_instance

def Admits (e : Layout Band) (w : World) : Prop :=
  0 < w.scale ∧ e.outer.fit w.body.outer w.scale ∧
    e.jade.fit w.body.jade w.scale ∧ e.inset.fit w.body.inset w.scale ∧
    e.amber.fit w.body.amber w.scale ∧
    (∀ i, (e.stands i).fit (w.body.stands i) w.scale) ∧ e.plumb.fit w.scale w.body.plumb

def Prism.area (p : Prism Int) : Int := (p.hx-p.lx)*(p.hy-p.ly)
def Prism.volume (p : Prism Int) : Int := p.area*p.depth

def volume (w : World) : Int :=
  w.body.outer.volume - (w.body.jade.volume-w.body.inset.volume) - w.body.amber.volume

def Prism.firstX (p : Prism Int) : Int := p.volume*(p.hx+p.lx)
def Prism.firstY (p : Prism Int) : Int := p.volume*(p.hy+p.ly)

def firstX (w : World) : Int :=
  w.body.outer.firstX - (w.body.jade.firstX-w.body.inset.firstX) - w.body.amber.firstX

def firstY (w : World) : Int :=
  w.body.outer.firstY - (w.body.jade.firstY-w.body.inset.firstY) - w.body.amber.firstY

-- Moments store twice the first moment to keep all coordinates integral.
def Prism.firstZ (p : Prism Int) (zPair : Int) : Int := p.volume*zPair

def firstZ (w : World) : Int :=
  let b := w.body
  let h := b.outer.depth
  b.outer.firstZ h - (b.jade.firstZ (2*h-b.jade.depth) - b.inset.firstZ (2*h-b.inset.depth)) -
    b.amber.firstZ (2*h-b.amber.depth)

def tiltUnit : Int := 10000

def plumbX (w : World) : Int := tiltUnit * w.scale * firstX w - w.body.plumb * firstZ w
def plumbY (w : World) : Int := tiltUnit * w.scale * firstY w
def plumbMass (w : World) : Int := tiltUnit * w.scale * volume w

def edge (w : World) (u v : Point Int) : Int :=
  (v.x-u.x)*plumbY w + (u.y-v.y)*plumbX w +
    (2*plumbMass w)*(v.y*u.x - v.x*u.y)

def stable (w : World) (i : Fin 4) : Prop :=
  let t := w.body.stands i
  0 < volume w ∧ 0 < edge w t.a t.b ∧ 0 < edge w t.b t.c ∧ 0 < edge w t.c t.a

def polarity (positive : Bool) : Int := if positive then 1 else -1

end PatternBalance
