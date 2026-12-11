import Spec

namespace YardCradle

theorem nearRefl (x : Int) : near x x := by
  unfold near
  omega

theorem partRefl (p : Part) : nearPart p p :=
  ⟨⟨nearRefl _, nearRefl _, nearRefl _, nearRefl _⟩, nearRefl _, nearRefl _⟩

theorem dockRefl (p : Dock) : nearDock p p :=
  ⟨⟨nearRefl _, nearRefl _, nearRefl _, nearRefl _⟩, nearRefl _, nearRefl _⟩

theorem nearNeg {x y : Int} (h : near x y) : near (-x) (-y) := by
  unfold near at *
  omega

theorem nearOrient (t : Bool) (x y : Part) (h : nearPart x y) :
    nearPart (orient t x) (orient t y) := by
  cases t
  · exact h
  · obtain ⟨⟨hw, he, hs, hn⟩, hx, hy⟩ := h
    exact ⟨⟨nearNeg he, nearNeg hw, nearNeg hn, nearNeg hs⟩, nearNeg hx, nearNeg hy⟩

theorem posedNear (e : Evidence) (w : World) (h : Admits e w) :
    nearPart (orient w.turned w.tipped) (orient e.turned e.tipped) := by
  rw [h.1]
  exact nearOrient _ _ _ h.2.1

theorem overlapMargin {s r sm rm : Rect} (hs : nearRect s sm) (hr : nearRect r rm)
    (spare : marginRest sm rm) : contained s r := by
  unfold nearRect near at *
  unfold marginRest at spare
  unfold contained
  omega

theorem markedDiffAbs {x y mark : Int} (hx : near x mark) (hy : near y mark) :
    (x-y).natAbs ≤ 40 := by
  unfold near at *
  by_cases hn : 0 ≤ x-y
  · have hnn := Int.natAbs_of_nonneg hn
    omega
  · have hnn := Int.ofNat_natAbs_of_nonpos (show x-y ≤ 0 by omega)
    omega

theorem concentricSafe {p s m : XY} {stack : Stack} (hp : nearXY p m) (hs : nearXY s m)
    (h : stackRange stack) : pinClose p s stack := by
  unfold pinClose
  have xrange := markedDiffAbs hp.1 hs.1
  have yrange := markedDiffAbs hp.2 hs.2
  have sqX := Nat.mul_le_mul xrange xrange
  have sqY := Nat.mul_le_mul yrange yrange
  obtain ⟨_, pinUpper, holeLower, _, _⟩ := h
  have gap : 58 ≤ stack.socketRadius - stack.pinRadius := by omega
  have sqGap := Nat.mul_le_mul gap gap
  omega

theorem safeOption (e : Evidence) (w : World) (bay : Bay) (h : Admits e w)
    (ok : observesFit e bay) : fits w bay := by
  obtain ⟨margin, pins⟩ := ok
  have pose := posedNear e w h
  have dock := h.2.2.1 bay
  refine ⟨overlapMargin pose.1 dock.1 margin, ?_, h.2.2.2.2.2.2.2⟩
  have pinPose := pose.2
  rw [pins] at pinPose
  exact concentricSafe pinPose dock.2 h.2.2.2

theorem westOption (e : Evidence) (w : World) (bay : Bay) (h : Admits e w)
    (over : pastWest e bay) : ¬ fits w bay := by
  intro f
  have p := (posedNear e w h).1.1
  have d := (h.2.2.1 bay).1.1
  have fit : (w.docks bay).rest.west ≤ (orient w.turned w.tipped).contact.west := f.1.1
  unfold near at p d
  unfold pastWest at over
  omega

theorem eastOption (e : Evidence) (w : World) (bay : Bay) (h : Admits e w)
    (over : pastEast e bay) : ¬ fits w bay := by
  intro f
  have p := (posedNear e w h).1.2.1
  have d := (h.2.2.1 bay).1.2.1
  have fit : (orient w.turned w.tipped).contact.east ≤ (w.docks bay).rest.east := f.1.2.1
  unfold near at p d
  unfold pastEast at over
  omega

theorem pinOption (e : Evidence) (w : World) (bay : Bay) (h : Admits e w)
    (off : pinTooEast e bay) : ¬ fits w bay := by
  intro f
  have p := (posedNear e w h).2.1
  have d := (h.2.2.1 bay).2.1
  obtain ⟨pinLower, _, _, holeUpper, _⟩ := h.2.2.2
  let dx := (orient w.turned w.tipped).pin.x - (w.docks bay).socket.x
  have offset : 75 ≤ dx := by
    unfold near at p d
    unfold pinTooEast at off
    dsimp [dx]
    omega
  have absDx := Int.natAbs_of_nonneg (show 0 ≤ dx by omega)
  have absLower : 75 ≤ dx.natAbs := by omega
  have clearance : w.stack.socketRadius - w.stack.pinRadius ≤ 74 := by omega
  have dist := Nat.mul_le_mul absLower absLower
  have room := Nat.mul_le_mul clearance clearance
  have leak := f.2.1
  unfold pinClose at leak
  change dx.natAbs * dx.natAbs + _ ≤ _ at leak
  omega

end YardCradle
