import Spec

namespace BoardGuide

theorem walnutMiddle (p : Seat) (l : LeftCue p true) (r : RightCue p false) :
    p.walnut = 1 := by
  have h := p.beech.isLt
  have hp : p.walnut.val = 1 := by
    change p.teal.val < p.walnut.val at l
    change p.walnut.val < p.beech.val at r
    omega
  exact Fin.ext hp

theorem walnutNear (p : Seat) (l : LeftCue p false) (r : RightCue p false) (d : Distinct p) :
    p.walnut = 0 := by
  have h0 := p.teal.isLt
  have h2 := p.beech.isLt
  have different : p.teal.val ≠ p.beech.val := fun h => d.2.1 (Fin.ext h)
  have hp : p.walnut.val = 0 := by
    change p.walnut.val < p.teal.val at l
    change p.walnut.val < p.beech.val at r
    omega
  exact Fin.ext hp

theorem walnutFar (p : Seat) (l : LeftCue p true) (r : RightCue p true) (d : Distinct p) :
    p.walnut = 2 := by
  have h1 := p.walnut.isLt
  have different : p.teal.val ≠ p.beech.val := fun h => d.2.1 (Fin.ext h)
  have hp : p.walnut.val = 2 := by
    change p.teal.val < p.walnut.val at l
    change p.beech.val < p.walnut.val at r
    omega
  exact Fin.ext hp

theorem crossesFaces (w : World) (i : Fin 4) (order : w.firstFace ≤ w.secondFace)
    (dy : 0 ≤ rise w) : Traverses w i ↔ BothFaces w i := by
  constructor
  · intro h
    exact ⟨h _ (Int.le_refl _) order, h _ order (Int.le_refl _)⟩
  · intro h x hx0 hx1
    have low := Int.mul_le_mul_of_nonneg_right
      (show w.firstFace - w.pinX ≤ x - w.pinX by omega) dy
    have high := Int.mul_le_mul_of_nonneg_right
      (show x - w.pinX ≤ w.secondFace - w.pinX by omega) dy
    exact ⟨Int.lt_of_lt_of_le h.1.1 (Int.add_le_add_left low _),
      Int.lt_of_le_of_lt (Int.add_le_add_left high _) h.2.2⟩

theorem lowerEnvelope (m s d n py rise a b r c : Int) (hm : 0 < m) (hs : 0 < s) (hd : 0 < d)
    (hn : 0 ≤ n) (hb : 0 ≤ b) (hp : s*a ≤ py) (hr : s*b ≤ rise)
    (ratio : r*d ≤ m*n) (numeric : m*c ≤ m*a + r*b) :
    d*(s*c) ≤ d*py+n*rise := by
  have hd0 := Int.le_of_lt hd
  have hs0 := Int.le_of_lt hs
  have p := Int.mul_le_mul_of_nonneg_left hp (show 0 ≤ m*d from Int.mul_nonneg (Int.le_of_lt hm) hd0)
  have q := Int.mul_le_mul_of_nonneg_left hr (show 0 ≤ m*n from Int.mul_nonneg (Int.le_of_lt hm) hn)
  have v := Int.mul_le_mul_of_nonneg_left ratio (Int.mul_nonneg hs0 hb)
  have u := Int.mul_le_mul_of_nonneg_left numeric (Int.mul_nonneg hd0 hs0)
  simp only [Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at p q v u
  apply Int.le_of_mul_le_mul_left (a := m) _ hm
  simp only [Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

theorem upperEnvelope (m s d n py rise a b r c : Int) (hm : 0 < m) (hs : 0 < s) (hd : 0 < d)
    (hn : 0 ≤ n) (hb : 0 ≤ b) (hp : py ≤ s*a) (hr : rise ≤ s*b)
    (ratio : m*n ≤ r*d) (numeric : m*a + r*b ≤ m*c) :
    d*py+n*rise ≤ d*(s*c) := by
  have hd0 := Int.le_of_lt hd
  have hs0 := Int.le_of_lt hs
  have p := Int.mul_le_mul_of_nonneg_left hp (show 0 ≤ m*d from Int.mul_nonneg (Int.le_of_lt hm) hd0)
  have q := Int.mul_le_mul_of_nonneg_left hr (show 0 ≤ m*n from Int.mul_nonneg (Int.le_of_lt hm) hn)
  have v := Int.mul_le_mul_of_nonneg_left ratio (Int.mul_nonneg hs0 hb)
  have u := Int.mul_le_mul_of_nonneg_left numeric (Int.mul_nonneg hd0 hs0)
  simp only [Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at p q v u
  apply Int.le_of_mul_le_mul_left (a := m) _ hm
  simp only [Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

end BoardGuide
