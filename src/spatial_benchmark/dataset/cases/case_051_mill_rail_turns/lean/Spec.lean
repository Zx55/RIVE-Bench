import SpatialProofs

namespace MillRail

structure Band where
  lo : Int
  hi : Int

def Band.fit (b : Band) (scale value : Int) : Prop :=
  b.lo * scale ≤ value ∧ value ≤ b.hi * scale

instance (b : Band) (scale value : Int) : Decidable (b.fit scale value) := by
  unfold Band.fit
  infer_instance

structure Lane (α : Type) where
  acrossX : α
  acrossY : α
  clip : α
  arm : α

structure World where
  scale : Int
  length : Int
  radius : Int
  lanes : Fin 4 → Lane Int

structure Evidence where
  length : Band
  radius : Band
  lanes : Fin 4 → Lane Band

def Lane.fit (e : Lane Band) (w : Lane Int) (scale : Int) : Prop :=
  e.acrossX.fit scale w.acrossX ∧ e.acrossY.fit scale w.acrossY ∧
  e.clip.fit scale w.clip ∧ e.arm.fit scale w.arm

instance (e : Lane Band) (w : Lane Int) (scale : Int) :
    Decidable (e.fit w scale) := by
  unfold Lane.fit
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.scale ∧ e.length.fit w.scale w.length ∧ e.radius.fit w.scale w.radius ∧
    ∀ i, (e.lanes i).fit (w.lanes i) w.scale

-- Reciprocal direction components 1/cos, 1/sin, and 1/max(cos,sin).
structure Coeff where
  den : Int
  x : Int
  y : Int
  cut : Int

def coeffDen : Int := 1000000

def positive (g : Coeff) : Bool :=
  decide (g.den = coeffDen ∧ 0 ≤ g.x ∧ 0 ≤ g.y ∧ 0 ≤ g.cut)

def InCell (g p : Coeff) : Prop :=
  0 < p.den ∧ g.x * p.den ≤ p.x * coeffDen ∧
    g.y * p.den ≤ p.y * coeffDen ∧ g.cut * p.den ≤ p.cut * coeffDen

def total (a b c : Int) (g : Coeff) : Int :=
  a*g.x + b*g.y + c*g.cut

def SafeGate (world : World) (i : Fin 4) : Prop :=
  let u := world.lanes i
  0 < world.length ∧ 0 ≤ world.radius ∧ world.radius ≤ 16 * world.scale ∧
  0 < u.acrossX - 40 * world.scale ∧ 0 < u.acrossY - 40 * world.scale ∧ 0 ≤ u.clip ∧
  max (u.acrossX - 40 * world.scale) (u.acrossY - 40 * world.scale) + u.clip
    < u.arm - 20 * world.scale ∧
  world.length + u.clip < u.arm - 20 * world.scale

def ClockwiseSweep (cells : List Coeff) (world : World) (i : Fin 4) : Prop :=
  SafeGate world i ∧
  ∀ g ∈ cells, ∀ p, InCell g p →
    world.length*p.den <
    total ((world.lanes i).acrossX - 40*world.scale)
          ((world.lanes i).acrossY - 40*world.scale) (world.lanes i).clip p

-- A rational angle uses tan(theta/2) = n/d, with 0 < n < d.
def direction (n d : Int) : Coeff :=
  let x := d*d - n*n
  let y := 2*n*d
  let z := d*d + n*n
  let mx := max x y
  ⟨x*y*mx, y*mx*z, x*mx*z, x*y*z⟩

def ReverseBlocked (world : World) (i : Fin 4) : Prop :=
  let u := world.lanes i
  (u.acrossX + u.clip)*283 < world.length*200 ∧
    u.acrossY*283 < world.length*200

def BothSensesBlocked (world : World) (i : Fin 4) : Prop :=
  (∃ n d : Int, 0 < n ∧ n < d ∧ 0 < (direction n d).den ∧
      total (world.lanes i).acrossX (world.lanes i).acrossY (world.lanes i).clip
        (direction n d) < world.length * (direction n d).den) ∧ ReverseBlocked world i

end MillRail
