import SpatialProofs

namespace TenderRoutes

inductive Turn where
  | leftCW | leftCCW | rightCW | rightCCW
  deriving DecidableEq

def opposite : Turn → Turn
  | .leftCW => .leftCCW
  | .leftCCW => .leftCW
  | .rightCW => .rightCCW
  | .rightCCW => .rightCW

@[simp] theorem oppositeOpposite (t : Turn) : opposite (opposite t) = t := by
  cases t <;> rfl

abbrev Word := List Turn

def step (s : Word) (t : Turn) : Word :=
  match s with
  | [] => [t]
  | h :: next => if h = opposite t then next else t :: h :: next

def normalized (word : Word) : Word := word.foldl step []

def reduced : Word → Prop
  | [] => True
  | [_] => True
  | a :: b :: s => a ≠ opposite b ∧ reduced (b :: s)

/-- Deletions and insertions of an adjacent opposite pair are the
    crossing-word operations of the two-post free-space model. -/
inductive Moves : Word → Word → Prop where
  | stay (w : Word) : Moves w w
  | erase (earlier suffix : Word) (t : Turn) :
      Moves (earlier ++ t :: opposite t :: suffix) (earlier ++ suffix)
  | insert (earlier suffix : Word) (t : Turn) :
      Moves (earlier ++ suffix) (earlier ++ t :: opposite t :: suffix)
  | compose {a b c : Word} : Moves a b → Moves b c → Moves a c

structure Chart where
  around : Fin 4 → Fin 4 → Bool
  partner : Fin 4 → Fin 10 → Fin 10

def bowMate (p : Fin 10) : Fin 10 := (#v[0,4,3,2,1,8,7,6,5,9]).get p

def branchId (p : Fin 10) : Fin 4 := (#v[0,0,1,1,0,2,3,3,2,0]).get p

def advance (g : Chart) (i : Fin 4) (p : Fin 10) : Fin 10 :=
  g.partner i (bowMate p)

def entries (g : Chart) (i : Fin 4) : List (Fin 10) :=
  let a := g.partner i 0
  let b := advance g i a
  let c := advance g i b
  let d := advance g i c
  [a,b,c,d]

def bowTurn (p : Fin 10) : Turn :=
  if p.val < 5 then
    if p < bowMate p then .leftCW else .leftCCW
  else
    if p < bowMate p then .rightCW else .rightCCW

def tracing (g : Chart) (i : Fin 4) : Word :=
  (entries g i).filterMap fun p =>
    if g.around i (branchId p) then some (bowTurn p) else none

def Valid (g : Chart) : Prop :=
  (∀ i p, g.partner i p ≠ p ∧ g.partner i (g.partner i p) = p) ∧
  (∀ i, let a := g.partner i 0
    let b := advance g i a
    let c := advance g i b
    let d := advance g i c
    advance g i d = 9 ∧
    0 < a.val ∧ a.val < 9 ∧ 0 < b.val ∧ b.val < 9 ∧
    0 < c.val ∧ c.val < 9 ∧ 0 < d.val ∧ d.val < 9 ∧
    branchId a ≠ branchId b ∧ branchId a ≠ branchId c ∧ branchId a ≠ branchId d ∧
    branchId b ≠ branchId c ∧ branchId b ≠ branchId d ∧ branchId c ≠ branchId d)

instance (g : Chart) : Decidable (Valid g) := by
  unfold Valid
  infer_instance

structure Clearance where
  postSeparation : Int
  postY : Int
  capRadius : Int
  capBottom : Int
  innerRadius : Int
  outerRadius : Int
  cordRadius : Int
  lowerGuide : Int
  highGuide : Int
  guidesY : Int
  portGap : Int

def Sized (c : Clearance) : Prop :=
  0 < c.cordRadius ∧ c.cordRadius < c.lowerGuide ∧
  c.highGuide+c.cordRadius < c.capBottom ∧
  18*c.cordRadius < c.highGuide-c.lowerGuide ∧
  c.capRadius+c.cordRadius < c.innerRadius ∧
  c.innerRadius+2*c.cordRadius < c.outerRadius ∧
  2*(c.outerRadius+c.cordRadius) < c.postSeparation ∧
  c.guidesY+c.capRadius+c.cordRadius < c.postY ∧
  2*c.cordRadius < c.portGap

instance (c : Clearance) : Decidable (Sized c) := by
  unfold Sized
  infer_instance

structure World where
  chart : Chart
  geometry : Clearance

def Physical (w : World) : Prop := Valid w.chart ∧ Sized w.geometry

instance (w : World) : Decidable (Physical w) := by
  unfold Physical
  infer_instance

def Observes (e : Chart) (w : World) : Prop :=
  (∀ i b, w.chart.around i b = e.around i b) ∧
  (∀ i p, w.chart.partner i p = e.partner i p)

instance (e : Chart) (w : World) : Decidable (Observes e w) := by
  unfold Observes
  infer_instance

def Straight (w : World) (i : Fin 4) : Prop := Moves (tracing w.chart i) []

def heldRoles (omitted : Nat) (a b : Chart) : Prop :=
  (omitted ≠ 1 → ∀ j, a.around 0 j = b.around 0 j ∧ a.around 2 j = b.around 2 j) ∧
  (omitted ≠ 2 → ∀ j, a.around 1 j = b.around 1 j ∧ a.around 3 j = b.around 3 j) ∧
  (omitted ≠ 3 → ∀ j, a.partner 0 j = b.partner 0 j ∧ a.partner 2 j = b.partner 2 j) ∧
  (omitted ≠ 4 → ∀ j, a.partner 1 j = b.partner 1 j ∧ a.partner 3 j = b.partner 3 j)

instance (omitted : Nat) (a b : Chart) : Decidable (heldRoles omitted a b) := by
  unfold heldRoles
  infer_instance

end TenderRoutes
