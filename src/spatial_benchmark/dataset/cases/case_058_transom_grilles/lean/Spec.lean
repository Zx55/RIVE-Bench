import SpatialProofs

namespace Transom

abbrev Cell := Fin 25
abbrev Bay := Fin 4
abbrev Profile := Bay → Cell → Bool

def swapBay (k : Bay) : Bay :=
  if k = 0 then 1 else if k = 1 then 0 else if k = 2 then 3 else 2

def swapRow (k : Bay) : Bay :=
  if k = 0 then 2 else if k = 1 then 3 else if k = 2 then 0 else 1

def reflect (c : Cell) : Cell :=
  ⟨5*(c.val/5)+(4-c.val%5), by have := c.isLt; omega⟩

def adjacent (a b : Cell) : Bool :=
  let x := a.val % 5
  let y := a.val / 5
  let u := b.val % 5
  let v := b.val / 5
  ((x+1 == u || u+1 == x) && y == v) ||
    ((y+1 == v || v+1 == y) && x == u)

structure Picture where
  front : Profile
  rear : Profile
  first : Bay → Cell
  second : Bay → Cell

def overlap (t : Picture) (flip slide : Bool) (k : Bay) (c : Cell) : Bool :=
  let row := if slide then swapRow k else k
  t.front k c && if flip then t.rear (swapBay row) (reflect c) else t.rear row c

inductive Reach (m : Cell → Bool) : Cell → Cell → Prop
  | stay (u : Cell) : m u = true → Reach m u u
  | next {s u : Cell} (v : Cell) : Reach m s u → adjacent u v = true →
      m v = true → Reach m s v

def connects (t : Picture) (flip slide : Bool) (k : Bay) : Prop :=
  Reach (overlap t flip slide k) (t.first k) (t.second k)

structure Band where
  lo : Int
  hi : Int

def Band.fit (b : Band) (scale v : Int) : Prop := b.lo*scale ≤ v ∧ v ≤ b.hi*scale

instance (b : Band) (s x : Int) : Decidable (b.fit s x) := by
  unfold Band.fit
  infer_instance

-- Geometry is in ten-thousandths of a cell, with any positive common scale.
structure Physical (α : Type) where
  core : α
  link : α
  cutError : α
  seatError : α
  markedError : α
  looseKey : α
  seatedKey : α

structure World where
  chart : Picture
  size : Physical Int
  scale : Int
  slide : Bool

structure Evidence where
  chart : Picture
  size : Physical Band
  slide : Bool

def Physical.fit (e : Physical Band) (s : Int) (w : Physical Int) : Prop :=
  e.core.fit s w.core ∧ e.link.fit s w.link ∧ e.cutError.fit s w.cutError ∧
  e.seatError.fit s w.seatError ∧ e.markedError.fit s w.markedError ∧
  e.looseKey.fit s w.looseKey ∧ e.seatedKey.fit s w.seatedKey

instance (e : Physical Band) (s : Int) (w : Physical Int) : Decidable (e.fit s w) := by
  unfold Physical.fit
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  w.chart = e.chart ∧ 0 < w.scale ∧ e.size.fit w.scale w.size ∧ w.slide = e.slide

def phase (w : World) : Bool :=
  xor (decide (w.size.looseKey < 0)) (decide (w.size.seatedKey < 0))

def evidencePhase (e : Evidence) : Bool :=
  xor (decide (e.size.looseKey.hi < 0)) (decide (e.size.seatedKey.hi < 0))

def stableGeometry (w : World) : Prop :=
  0 ≤ w.size.cutError ∧ 0 ≤ w.size.seatError ∧ 0 ≤ w.size.markedError ∧
  w.size.cutError + w.size.seatError + w.size.markedError < w.size.core ∧
  w.size.cutError + w.size.seatError < w.size.link ∧
  w.size.core + w.size.cutError + w.size.seatError < 5000*w.scale ∧
  w.size.link + w.size.cutError + w.size.seatError < 5000*w.scale

def answer (w : World) (k : Bay) : Prop :=
  connects w.chart (phase w) w.slide k

end Transom
