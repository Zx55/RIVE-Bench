import Spec

namespace Cradle

theorem oppositeFaces {q : Offsets} {m : Motion} (h : Feasible q m) :
    0 ≤ m.omega*(q.east-q.west) ∧ 0 ≤ m.omega*(q.south-q.north) := by
  unfold Feasible leftGap rightGap bottomGap topGap at h
  simp only [Int.mul_sub]
  omega

theorem lockedOfOpposite {q : Offsets} (signs : opposite q) : Locked q := by
  intro m feasible
  have pair := oppositeFaces feasible
  have stationary : m.omega = 0 := by
    rcases signs with ⟨e,n⟩ | ⟨e,n⟩
    · by_cases w : 0 < m.omega
      · have bad := Int.mul_neg_of_pos_of_neg w (by omega : q.south-q.north<0)
        omega
      · by_cases w' : m.omega < 0
        · have bad := Int.mul_neg_of_neg_of_pos w' (by omega : 0<q.east-q.west)
          omega
        · omega
    · by_cases w : 0 < m.omega
      · have bad := Int.mul_neg_of_pos_of_neg w (by omega : q.east-q.west<0)
        omega
      · by_cases w' : m.omega < 0
        · have bad := Int.mul_neg_of_neg_of_pos w' (by omega : 0<q.south-q.north)
          omega
        · omega
  unfold Feasible leftGap rightGap bottomGap topGap at feasible
  rw [stationary, Int.zero_mul, Int.zero_mul, Int.zero_mul, Int.zero_mul] at feasible
  have eqU : m.u=0 := by omega
  have eqV : m.v=0 := by omega
  rcases m with ⟨u,v,o⟩
  change u=0 at eqU
  change v=0 at eqV
  change o=0 at stationary
  simp [eqU,eqV,stationary]

theorem movesPositive {q : Offsets} (e : q.west<q.east) (n : q.north<q.south) :
    StrictMotion q ⟨q.west+q.east,-(q.south+q.north),2⟩ := by
  simp only [StrictMotion, leftGap, rightGap, bottomGap, topGap]
  omega

theorem movesNegative {q : Offsets} (e : q.east<q.west) (n : q.south<q.north) :
    StrictMotion q ⟨-(q.west+q.east),q.south+q.north,-2⟩ := by
  simp only [StrictMotion, leftGap, rightGap, bottomGap, topGap]
  omega

theorem strictExists {q : Offsets} (h : sameSense q) : ∃ m, StrictMotion q m := by
  rcases h with ⟨e,n⟩ | ⟨e,n⟩
  · exact ⟨_,movesPositive e n⟩
  · exact ⟨_,movesNegative e n⟩

theorem freeOfSameSense {q : Offsets} (h : sameSense q) : ¬ Locked q := by
  intro goal
  obtain ⟨m,a,b,c,d,nonzero⟩ := strictExists h
  have zero : m = ⟨0,0,0⟩ := goal m
    ⟨Int.le_of_lt a, Int.le_of_lt b, Int.le_of_lt c, Int.le_of_lt d⟩
  apply nonzero
  simpa only [zero]

theorem below {a b : Band} {x y scale : Int} (s : 0 < scale)
    (hx : a.contains scale x) (hy : b.contains scale y) (guard : a.hi < b.lo) :
    x < y :=
  Int.lt_of_le_of_lt hx.2
    (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right guard s) hy.1)

theorem jamRising {w : World} {s : Source} (read : w.fits s) (i : Fin 4)
    (g1 : s.west.hi < (s.alternative i).east.lo)
    (g2 : s.south.hi < (s.alternative i).north.lo) : Locked (w.offsets i) :=
  lockedOfOpposite (Or.inl
    ⟨below read.1 read.2.1 (read.2.2.2 i).1 g1,
     below read.1 read.2.2.1 (read.2.2.2 i).2 g2⟩)

theorem jamFalling {w : World} {s : Source} (read : w.fits s) (i : Fin 4)
    (g1 : (s.alternative i).east.hi < s.west.lo)
    (g2 : (s.alternative i).north.hi < s.south.lo) : Locked (w.offsets i) :=
  lockedOfOpposite (Or.inr
    ⟨below read.1 (read.2.2.2 i).1 read.2.1 g1,
     below read.1 (read.2.2.2 i).2 read.2.2.1 g2⟩)

theorem freeFalling {w : World} {s : Source} (read : w.fits s) (i : Fin 4)
    (g1 : (s.alternative i).east.hi < s.west.lo)
    (g2 : s.south.hi < (s.alternative i).north.lo) : sameSense (w.offsets i) :=
  Or.inr
    ⟨below read.1 (read.2.2.2 i).1 read.2.1 g1,
     below read.1 read.2.2.1 (read.2.2.2 i).2 g2⟩

theorem freeRising {w : World} {s : Source} (read : w.fits s) (i : Fin 4)
    (g1 : s.west.hi < (s.alternative i).east.lo)
    (g2 : (s.alternative i).north.hi < s.south.lo) : sameSense (w.offsets i) :=
  Or.inl
    ⟨below read.1 read.2.1 (read.2.2.2 i).1 g1,
     below read.1 (read.2.2.2 i).2 read.2.2.1 g2⟩

end Cradle
