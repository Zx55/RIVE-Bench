import Spec

open SpatialProofs

namespace ServiceCorridor

def inside (inner outer : Rect) : Prop :=
  outer.left ≤ inner.left ∧ inner.right ≤ outer.right ∧
  outer.bottom ≤ inner.bottom ∧ inner.top ≤ outer.top

instance (inner outer : Rect) : Decidable (inside inner outer) := by
  unfold inside
  infer_instance

theorem smallerFootprintClear {inner outer obstacle : Rect}
    (contained : inside inner outer) (clear : separates outer obstacle = true) :
    separates inner obstacle = true := by
  have ⟨hl, hr, hb, ht⟩ := contained
  simp only [separates, decide_eq_true_eq] at clear ⊢
  rcases clear with h | h | h | h
  · exact Or.inl (by omega)
  · exact Or.inr (Or.inl (by omega))
  · exact Or.inr (Or.inr (Or.inl (by omega)))
  · exact Or.inr (Or.inr (Or.inr (by omega)))

def insertCut (x : Int) : List Int → List Int
  | [] => [x]
  | y :: ys => if x < y then x :: y :: ys else if x = y then y :: ys else y :: insertCut x ys

/-- The endpoints of the observed rectangles induce a finite rectangular subdivision. -/
def cells (low high : Int) (cuts : List Int) : List (Int × Int) :=
  let interior := cuts.filter (fun x => decide (low < x ∧ x < high))
  let ordered := low :: interior.foldr insertCut [high]
  ordered.zip ordered.tail

def photoCover (target : Rect) (patches : List Rect) : Bool :=
  let cols := cells target.left target.right (patches.flatMap (fun r => [r.left, r.right]))
  let rows := cells target.bottom target.top (patches.flatMap (fun r => [r.bottom, r.top]))
  !cols.isEmpty && !rows.isEmpty && cols.all fun (x₁, x₂) =>
    rows.all fun (y₁, y₂) => patches.any fun r => decide (inside ⟨x₁, y₁, x₂, y₂⟩ r)

def translations (width length : Int) : List Position → List Rect
  | a :: b :: rest => translation a b width length :: translations width length (b :: rest)
  | _ => []

def coveredPath (width length radius : Int) (path : List Position)
    (observations : List (List Rect)) : Bool :=
  let swept := translations width length path ++ (path.tail.dropLast.map fun p => turn p radius)
  decide (0 < width ∧ width % 2 = 0 ∧ 0 < length ∧ length % 2 = 0 ∧
    0 < radius ∧ width ^ 2 + length ^ 2 ≤ 4 * radius ^ 2) &&
    (path.zip path.tail).all (fun (a, b) => decide ((a.x = b.x) ≠ (a.y = b.y))) &&
    !swept.isEmpty && swept.length == observations.length &&
    (swept.zip observations).all fun (rect, patches) => photoCover rect patches

theorem ambiguityFromPair {W : Type} (first second : W) (observed : W → Prop)
    (option : W → Prop) (options : List (W → Prop)) (member : option ∈ options)
    (seenFirst : observed first) (seenSecond : observed second)
    (yes : option first) (no : ¬ option second) :
    OptionsUnderdetermined observed options := by
  exact ⟨first, second, seenFirst, seenSecond, option, member, fun eq => no (eq.mp yes)⟩

end ServiceCorridor
