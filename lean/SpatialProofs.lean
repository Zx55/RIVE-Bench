import Lean

namespace SpatialProofs

/-- All length coordinates are expressed in the same integer unit. -/
structure Interval where
  lo : Int
  hi : Int
  deriving DecidableEq, Repr

def Interval.Contains (i : Interval) (x : Int) : Prop :=
  i.lo ≤ x ∧ x ≤ i.hi

theorem strictlySeparated {a b : Interval} {x y : Int}
    (hx : a.Contains x) (hy : b.Contains y) (margin : a.hi < b.lo) :
    x < y := by
  have h₁ := hx.2
  have h₂ := hy.1
  omega

/-- Insufficiency means admissible worlds disagree on at least one geometric option. -/
def OptionsUnderdetermined {World : Type} (admissible : World → Prop)
    (options : List (World → Prop)) : Prop :=
  ∃ first second, admissible first ∧ admissible second ∧
    ∃ option ∈ options, ¬ (option first ↔ option second)

theorem stableOptions {World : Type} {admissible : World → Prop}
    {options : List (World → Prop)}
    (stable : ∀ first second, admissible first → admissible second →
      ∀ option ∈ options, option first ↔ option second) :
    ¬ OptionsUnderdetermined admissible options := by
  rintro ⟨first, second, left, right, option, member, disagree⟩
  exact disagree (stable first second left right option member)

structure Size where
  width : Int
  depth : Int
  height : Int
  deriving DecidableEq, Repr

/-- Fixed orientation, strict clearance along each axis of a rectangular bay. -/
def Fits (box bay : Size) : Prop :=
  box.width < bay.width ∧ box.depth < bay.depth ∧ box.height < bay.height

instance (box bay : Size) : Decidable (Fits box bay) := by
  unfold Fits
  infer_instance

structure SizeBounds where
  width : Interval
  depth : Interval
  height : Interval
  deriving Repr

def SizeBounds.Contains (bounds : SizeBounds) (size : Size) : Prop :=
  bounds.width.Contains size.width ∧
    bounds.depth.Contains size.depth ∧ bounds.height.Contains size.height

theorem fitFromBounds {box bay : SizeBounds} {actualBox actualBay : Size}
    (hb : box.Contains actualBox) (ha : bay.Contains actualBay)
    (width : box.width.hi < bay.width.lo)
    (depth : box.depth.hi < bay.depth.lo)
    (height : box.height.hi < bay.height.lo) :
    Fits actualBox actualBay :=
  ⟨strictlySeparated hb.1 ha.1 width, strictlySeparated hb.2.1 ha.2.1 depth,
    strictlySeparated hb.2.2 ha.2.2 height⟩

theorem blockedDepthFromBounds {box bay : SizeBounds} {actualBox actualBay : Size}
    (hb : box.Contains actualBox) (ha : bay.Contains actualBay)
    (depth : bay.depth.hi < box.depth.lo) :
    ¬ Fits actualBox actualBay := by
  intro fits
  have reverse := strictlySeparated ha.2.1 hb.2.1 depth
  have forward := fits.2.1
  omega

inductive Side where
  | left | right
  deriving DecidableEq, Repr, BEq

def Side.other : Side → Side
  | .left => .right
  | .right => .left

/-- For two distinct unbranched cords, these are the two possible permutations. -/
inductive Pairing where
  | straight | crossed
  deriving DecidableEq, Repr, BEq

def Pairing.exit (route : Pairing) (entry : Side) : Side :=
  match route with
  | .straight => entry
  | .crossed => entry.other

theorem oneLinkDeterminesPairing {first second : Pairing} {entry : Side}
    (link : first.exit entry = second.exit entry) :
    first = second := by
  cases first <;> cases second <;> cases entry <;> simp_all [Pairing.exit, Side.other]

/-- A visible link on either strand determines the answer for the queried strand. -/
theorem outletFromOneLink (witness actual : Pairing) (seen lamp : Side)
    (link : actual.exit seen = witness.exit seen) :
    actual.exit lamp = witness.exit lamp := by
  rw [oneLinkDeterminesPairing link]

structure Point where
  x : Int
  y : Int
  z : Int
  deriving Repr

structure Opening where
  depth : Interval
  horizontal : Interval
  vertical : Interval
  deriving Repr

def numerator (fromCoord toCoord fromY toY plane : Int) : Int :=
  fromCoord * (toY - fromY) + (toCoord - fromCoord) * (plane - fromY)

def atPlane (span : Interval) (fromCoord toCoord fromY toY plane : Int) : Prop :=
  span.lo * (toY - fromY) < numerator fromCoord toCoord fromY toY plane ∧
    numerator fromCoord toCoord fromY toY plane < span.hi * (toY - fromY)

theorem disjointAtPlane {left right : Interval} {a b y0 y1 plane : Int}
    (apart : left.hi ≤ right.lo) (ordered : y0 < y1)
    (onLeft : atPlane left a b y0 y1 plane)
    (onRight : atPlane right a b y0 y1 plane) : False := by
  have products := Int.mul_le_mul_of_nonneg_right apart (by omega : 0 ≤ y1 - y0)
  have upper := onLeft.2
  have lower := onRight.1
  omega

instance (span : Interval) (fromCoord toCoord fromY toY plane : Int) :
    Decidable (atPlane span fromCoord toCoord fromY toY plane) := by
  unfold atPlane
  infer_instance

def coversOpening (door : Opening) (eye target : Point) : Prop :=
  eye.y < door.depth.lo ∧ door.depth.lo ≤ door.depth.hi ∧ door.depth.hi < target.y ∧
  atPlane door.horizontal eye.x target.x eye.y target.y door.depth.lo ∧
  atPlane door.horizontal eye.x target.x eye.y target.y door.depth.hi ∧
  atPlane door.vertical eye.z target.z eye.y target.y door.depth.lo ∧
  atPlane door.vertical eye.z target.z eye.y target.y door.depth.hi

instance (door : Opening) (eye target : Point) : Decidable (coversOpening door eye target) := by
  unfold coversOpening
  infer_instance

private theorem affineBetween {a base lo hi x : Int}
    (hLo : lo ≤ x) (hHi : x ≤ hi) :
    (a * (lo - base) ≤ a * (x - base) ∧ a * (x - base) ≤ a * (hi - base)) ∨
      (a * (hi - base) ≤ a * (x - base) ∧ a * (x - base) ≤ a * (lo - base)) := by
  by_cases h : 0 ≤ a
  · exact Or.inl ⟨Int.mul_le_mul_of_nonneg_left (by omega) h,
                  Int.mul_le_mul_of_nonneg_left (by omega) h⟩
  · exact Or.inr ⟨Int.mul_le_mul_of_nonpos_left (by omega) (by omega),
                  Int.mul_le_mul_of_nonpos_left (by omega) (by omega)⟩

theorem insideBetweenPlanes {span : Interval} {a b y0 y1 lo hi plane : Int}
    (front : atPlane span a b y0 y1 lo)
    (back : atPlane span a b y0 y1 hi)
    (hLo : lo ≤ plane) (hHi : plane ≤ hi) :
    atPlane span a b y0 y1 plane := by
  unfold atPlane numerator at *
  rcases affineBetween (a := b - a) (base := y0) hLo hHi with h | h
  · omega
  · omega

theorem clearSlab (door : Opening) (eye target : Point) (pass : coversOpening door eye target)
    (plane : Int) (inDepth : door.depth.Contains plane) :
    atPlane door.horizontal eye.x target.x eye.y target.y plane ∧
    atPlane door.vertical eye.z target.z eye.y target.y plane :=
  ⟨insideBetweenPlanes pass.2.2.2.1 pass.2.2.2.2.1 inDepth.1 inDepth.2,
   insideBetweenPlanes pass.2.2.2.2.2.1 pass.2.2.2.2.2.2 inDepth.1 inDepth.2⟩

def Interval.ContainsRatio (i : Interval) (num den : Int) : Prop :=
  0 < den ∧ i.lo * den ≤ num ∧ num ≤ i.hi * den

theorem horizontalClearFromBounds {crossing opening : Interval} {num den : Int}
    (hx : crossing.ContainsRatio num den) (left : opening.lo < crossing.lo)
    (right : crossing.hi < opening.hi) :
    opening.lo * den < num ∧ num < opening.hi * den :=
  ⟨Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right left hx.1) hx.2.1,
   Int.lt_of_le_of_lt hx.2.2 (Int.mul_lt_mul_of_pos_right right hx.1)⟩

theorem horizontalBlockedLeftFromBounds {crossing : Interval} {num den jamb : Int}
    (hx : crossing.ContainsRatio num den) (margin : crossing.hi < jamb) : num < jamb * den :=
  Int.lt_of_le_of_lt hx.2.2 (Int.mul_lt_mul_of_pos_right margin hx.1)

def blockedOnLeft (door : Opening) (eye target : Point) (plane : Int) : Prop :=
  door.depth.Contains plane ∧
  numerator eye.x target.x eye.y target.y plane < door.horizontal.lo * (target.y - eye.y)

theorem blockAtPlane {door : Opening} {eye target : Point} {plane : Int}
    (blocked : blockedOnLeft door eye target plane) : ¬ coversOpening door eye target := by
  intro pass
  have h := (clearSlab door eye target pass plane blocked.1).1.1
  have h' := blocked.2
  omega

structure PointBox where
  x : Interval
  y : Interval
  z : Interval
  deriving Repr

def PointBox.Contains (box : PointBox) (p : Point) : Prop :=
  box.x.Contains p.x ∧ box.y.Contains p.y ∧ box.z.Contains p.z

def Point.reflectX (plane : Int) (p : Point) : Point :=
  ⟨2 * plane - p.x, p.y, p.z⟩

def PointBox.reflectX (plane : Int) (box : PointBox) : PointBox :=
  ⟨⟨2 * plane - box.x.hi, 2 * plane - box.x.lo⟩, box.y, box.z⟩

theorem PointBox.reflectedContains {plane : Int} {box : PointBox} {p : Point}
    (contained : box.Contains p) : (box.reflectX plane).Contains (p.reflectX plane) := by
  have ⟨⟨lo, hi⟩, rest⟩ := contained
  exact ⟨⟨by change 2 * plane - box.x.hi ≤ 2 * plane - p.x; omega,
           by change 2 * plane - p.x ≤ 2 * plane - box.x.lo; omega⟩, rest⟩

def Interval.disjoint (a b : Interval) : Bool :=
  decide (a.hi < b.lo ∨ b.hi < a.lo)

def PointBox.disjoint (a b : PointBox) : Bool :=
  a.x.disjoint b.x || a.y.disjoint b.y || a.z.disjoint b.z

def emptyWindow (window : Opening) (obstacles : List PointBox) : Bool :=
  obstacles.all (PointBox.disjoint ⟨window.horizontal, window.depth, window.vertical⟩)

def dot (a b : Point) : Int := a.x * b.x + a.y * b.y + a.z * b.z

structure ClipPlane where
  inward : Point
  offset : Int
  deriving Repr

def ClipPlane.Inside (plane : ClipPlane) (p : Point) : Prop :=
  plane.offset ≤ dot plane.inward p

instance (plane : ClipPlane) (p : Point) : Decidable (plane.Inside p) := by
  unfold ClipPlane.Inside
  infer_instance

def axisMaximum (normal : Int) (span : Interval) : Int :=
  if 0 ≤ normal then normal * span.hi else normal * span.lo

theorem axisUpper {x n : Int} {span : Interval} (bound : span.Contains x) :
    n * x ≤ axisMaximum n span := by
  unfold axisMaximum
  split
  next h => exact Int.mul_le_mul_of_nonneg_left bound.2 h
  next h => exact Int.mul_le_mul_of_nonpos_left (by omega) bound.1

def boxMaximum (normal : Point) (box : PointBox) : Int :=
  axisMaximum normal.x box.x + axisMaximum normal.y box.y + axisMaximum normal.z box.z

theorem excludesClippedBox {plane : ClipPlane} {box : PointBox}
    (margin : boxMaximum plane.inward box < plane.offset) {p : Point}
    (contained : box.Contains p) : ¬ plane.Inside p := by
  intro inside
  have hx := axisUpper (n := plane.inward.x) contained.1
  have hy := axisUpper (n := plane.inward.y) contained.2.1
  have hz := axisUpper (n := plane.inward.z) contained.2.2
  unfold boxMaximum at margin
  unfold ClipPlane.Inside dot at inside
  omega

structure RayFraction where
  num : Int
  den : Int

def fractionLt (a b : RayFraction) : Bool :=
  decide (a.num * b.den < b.num * a.den)

def fractionMin (a b : RayFraction) : RayFraction :=
  if fractionLt a b then a else b

def fractionMax (a b : RayFraction) : RayFraction :=
  if fractionLt a b then b else a

/-- The parameter interval on one axis, with positive denominators. -/
def axisWindow (bounds : Interval) (start finish : Int) : RayFraction × RayFraction :=
  if start < finish then
    (⟨bounds.lo - start, finish - start⟩, ⟨bounds.hi - start, finish - start⟩)
  else if finish < start then
    (⟨start - bounds.hi, start - finish⟩, ⟨start - bounds.lo, start - finish⟩)
  else if bounds.lo ≤ start ∧ start ≤ bounds.hi then
    (⟨0, 1⟩, ⟨1, 1⟩)
  else
    (⟨1, 1⟩, ⟨0, 1⟩)

def missesBox (start finish : Point) (obstacle : PointBox) : Bool :=
  let x := axisWindow obstacle.x start.x finish.x
  let y := axisWindow obstacle.y start.y finish.y
  let z := axisWindow obstacle.z start.z finish.z
  let hi := fractionMin ⟨1, 1⟩ (fractionMin x.2 (fractionMin y.2 z.2))
  let lo := fractionMax ⟨0, 1⟩ (fractionMax x.1 (fractionMax y.1 z.1))
  fractionLt hi lo

def pathClear (start finish : Point) (obstacles : List PointBox) : Bool :=
  obstacles.all (missesBox start finish)

def mirrorBounceX (x : Int) (ys zs : Interval) (eye hit target : Point) : Bool :=
  let virtualX := 2 * x - target.x
  decide (virtualX < x ∧ x < eye.x ∧ hit.x = x ∧
    ys.lo < hit.y ∧ hit.y < ys.hi ∧ zs.lo < hit.z ∧ hit.z < zs.hi ∧
    (virtualX - eye.x) * (hit.y - eye.y) = (x - eye.x) * (target.y - eye.y) ∧
    (virtualX - eye.x) * (hit.z - eye.z) = (x - eye.x) * (target.z - eye.z))

def mirrorSampleVisible (x : Int) (ys zs : Interval) (eye hit target : Point)
    (clip : List ClipPlane) (obstacles : List PointBox) : Bool :=
  mirrorBounceX x ys zs eye hit target &&
    clip.all (fun plane => decide (plane.Inside hit)) &&
    pathClear eye hit obstacles && pathClear hit target obstacles

def Interval.ends (span : Interval) : List Int := [span.lo, span.hi]

private theorem affinePos {span : Interval} {value slope zero bias : Int}
    (member : span.Contains value)
    (low : 0 < slope * (span.lo - zero) + bias)
    (high : 0 < slope * (span.hi - zero) + bias) :
    0 < slope * (value - zero) + bias := by
  by_cases h : 0 ≤ slope
  · have h' := Int.mul_le_mul_of_nonneg_left (show span.lo - zero ≤ value - zero by
      have := member.1; omega) h
    omega
  · have h' := Int.mul_le_mul_of_nonpos_left (show slope ≤ 0 by omega)
      (show value - zero ≤ span.hi - zero by have := member.2; omega)
    omega

private theorem reflectedAffinePos {span : Interval} {value slope zero bias : Int}
    (member : span.Contains value)
    (low : 0 < slope * (zero - span.lo) + bias)
    (high : 0 < slope * (zero - span.hi) + bias) :
    0 < slope * (zero - value) + bias := by
  by_cases h : 0 ≤ slope
  · have h' := Int.mul_le_mul_of_nonneg_left (show zero - span.hi ≤ zero - value by
      have := member.2; omega) h
    omega
  · have h' := Int.mul_le_mul_of_nonpos_left (show slope ≤ 0 by omega)
      (show zero - value ≤ zero - span.lo by have := member.1; omega)
    omega

def affineSide (bound plane a b y0 y1 : Int) : Int :=
  (a - bound) * (y1 - plane) + (b - bound) * (plane - y0)

def affineCorners (start finish startY finishY : Interval) (bound plane : Int) : Bool :=
  start.ends.all (fun a => finish.ends.all (fun b => startY.ends.all (fun y0 =>
    finishY.ends.all (fun y1 => decide (0 < affineSide bound plane a b y0 y1)))))

theorem positiveAcrossCorners {start finish startY finishY : Interval}
    {bound plane a b y0 y1 : Int}
    (ha : start.Contains a) (hb : finish.Contains b)
    (h0 : startY.Contains y0) (h1 : finishY.Contains y1)
    (corners : affineCorners start finish startY finishY bound plane = true) :
    0 < affineSide bound plane a b y0 y1 := by
  have atCorners (u v i j : Int) (hu : u ∈ start.ends) (hv : v ∈ finish.ends)
      (hi : i ∈ startY.ends) (hj : j ∈ finishY.ends) :
      0 < affineSide bound plane u v i j := by
    unfold affineCorners at corners
    have p := List.all_eq_true.mp corners u hu
    have q := List.all_eq_true.mp p v hv
    have r := List.all_eq_true.mp q i hi
    exact of_decide_eq_true (List.all_eq_true.mp r j hj)
  have anyY1 (u v i : Int) (hu : u ∈ start.ends) (hv : v ∈ finish.ends)
      (hi : i ∈ startY.ends) : 0 < affineSide bound plane u v i y1 :=
    affinePos h1
      (atCorners u v i finishY.lo hu hv hi (by simp [Interval.ends]))
      (atCorners u v i finishY.hi hu hv hi (by simp [Interval.ends]))
  have anyY0 (u v : Int) (hu : u ∈ start.ends) (hv : v ∈ finish.ends) :
      0 < affineSide bound plane u v y0 y1 := by
    have l := anyY1 u v startY.lo hu hv (by simp [Interval.ends])
    have h := anyY1 u v startY.hi hu hv (by simp [Interval.ends])
    simpa only [affineSide, Int.add_comm] using
      reflectedAffinePos (slope := v - bound) (zero := plane)
        (bias := (u - bound) * (y1 - plane)) h0
        (by simpa only [affineSide, Int.add_comm] using l)
        (by simpa only [affineSide, Int.add_comm] using h)
  have anyFinish (u : Int) (hu : u ∈ start.ends) : 0 < affineSide bound plane u b y0 y1 := by
    have l := anyY0 u finish.lo hu (by simp [Interval.ends])
    have h := anyY0 u finish.hi hu (by simp [Interval.ends])
    simpa only [affineSide, Int.add_comm, Int.mul_comm] using
      affinePos (slope := plane - y0) (zero := bound) (bias := (u - bound) * (y1 - plane)) hb
        (by simpa only [affineSide, Int.add_comm, Int.mul_comm] using l)
        (by simpa only [affineSide, Int.add_comm, Int.mul_comm] using h)
  simpa only [affineSide, Int.mul_comm] using
    affinePos (slope := y1 - plane) (zero := bound) (bias := (b - bound) * (plane - y0)) ha
      (by simpa only [affineSide, Int.mul_comm] using anyFinish start.lo (by simp [Interval.ends]))
      (by simpa only [affineSide, Int.mul_comm] using anyFinish start.hi (by simp [Interval.ends]))

def Interval.reversed (span : Interval) : Interval := ⟨-span.hi, -span.lo⟩

theorem Interval.negContained {span : Interval} {value : Int}
    (included : span.Contains value) : span.reversed.Contains (-value) := by
  change -span.hi ≤ -value ∧ -value ≤ -span.lo
  have ⟨lo, hi⟩ := included
  constructor <;> omega

theorem atPlaneFromCorners {span start finish startY finishY : Interval}
    {a b y0 y1 plane : Int}
    (ha : start.Contains a) (hb : finish.Contains b)
    (h0 : startY.Contains y0) (h1 : finishY.Contains y1)
    (lo : affineCorners start finish startY finishY span.lo plane = true)
    (hi : affineCorners start.reversed finish.reversed startY finishY (-span.hi) plane = true) :
    atPlane span a b y0 y1 plane := by
  have hlo := positiveAcrossCorners ha hb h0 h1 lo
  have hhi := positiveAcrossCorners (Interval.negContained ha) (Interval.negContained hb) h0 h1 hi
  unfold atPlane numerator
  simp only [affineSide, Int.sub_mul, Int.mul_sub, Int.neg_mul] at *
  constructor <;> omega

/-- The four Boolean tests certify both coordinates at both edges of one clear slab. -/
def sliceCorners (window : Opening) (eye target : PointBox) (y : Int) : Bool :=
  affineCorners eye.x target.x eye.y target.y window.horizontal.lo y &&
  affineCorners eye.x.reversed target.x.reversed eye.y target.y (-window.horizontal.hi) y &&
  affineCorners eye.z target.z eye.y target.y window.vertical.lo y &&
  affineCorners eye.z.reversed target.z.reversed eye.y target.y (-window.vertical.hi) y

def windowCorners (window : Opening) (eye target : PointBox) : Bool :=
  sliceCorners window eye target window.depth.lo && sliceCorners window eye target window.depth.hi

theorem checkedWindow {window : Opening} {eyeBox targetBox : PointBox} {eye target : Point}
    (observedEye : eyeBox.Contains eye) (observedTarget : targetBox.Contains target)
    (corners : windowCorners window eyeBox targetBox = true) (y : Int)
    (inside : window.depth.Contains y) :
    atPlane window.horizontal eye.x target.x eye.y target.y y ∧
    atPlane window.vertical eye.z target.z eye.y target.y y := by
  simp only [windowCorners, sliceCorners, Bool.and_eq_true] at corners
  rcases corners with ⟨⟨⟨⟨lxl, lxh⟩, lzl⟩, lzh⟩, ⟨⟨⟨hxl, hxh⟩, hzl⟩, hzh⟩⟩
  have lx := atPlaneFromCorners observedEye.1 observedTarget.1
    observedEye.2.1 observedTarget.2.1 lxl lxh
  have hx := atPlaneFromCorners observedEye.1 observedTarget.1
    observedEye.2.1 observedTarget.2.1 hxl hxh
  have lz := atPlaneFromCorners observedEye.2.2 observedTarget.2.2
    observedEye.2.1 observedTarget.2.1 lzl lzh
  have hz := atPlaneFromCorners observedEye.2.2 observedTarget.2.2
    observedEye.2.1 observedTarget.2.1 hzl hzh
  exact ⟨insideBetweenPlanes lx hx inside.1 inside.2,
         insideBetweenPlanes lz hz inside.1 inside.2⟩

end SpatialProofs
