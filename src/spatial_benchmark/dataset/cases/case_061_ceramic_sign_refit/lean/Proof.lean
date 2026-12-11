import Spec

namespace CeramicRefit

theorem fitTransfer {e : Evidence} {w : World} {o : Order}
    (a : Admits e w) : fits w.assembly o ↔ fits e.assembly o := by
  unfold fits interfaceFits
  simp only [a.2.1, a.2.2.1]

theorem fitInList {s : Building} {o : Order} :
    fits s o ↔ o ∈ fitting s := by
  simp only [fitting, fits, List.mem_filter, decide_eq_true_eq]

theorem positiveSeam {e : Evidence} {w : World} {o : Order} (a : Admits e w)
    (r : Fin 4) (i : Fin 5) :
    let x := seam e.paint o r i
    let y := seam w.paint o r i
    x.1.holds w.den y.1 ∧ x.2.holds w.den y.2 := by
  have h := a.2.2.2.1
  have t := a.2.2.2.2
  unfold seam
  split
  · exact ⟨(t r).1, (h o.a r).1⟩
  split
  · exact ⟨(h o.a r).2, (h o.b r).1⟩
  split
  · exact ⟨(h o.b r).2, (h o.c r).1⟩
  split
  · exact ⟨(h o.c r).2, (h o.d r).1⟩
  · exact ⟨(h o.d r).2, (t r).2⟩

theorem soundHit {e : Span SpatialProofs.Interval × Span SpatialProofs.Interval}
    {w : Span Int × Span Int} {d : Int} (hd : 0 < d)
    (left : e.1.holds d w.1) (right : e.2.holds d w.2) (g : hitGuard e) :
    hit w := by
  have b := Int.mul_lt_mul_of_pos_right g.1 hd
  have c := Int.mul_lt_mul_of_pos_right g.2 hd
  exact ⟨Int.le_trans left.1.2 (Int.le_trans (Int.le_of_lt b) right.2.1),
         Int.le_trans right.1.2 (Int.le_trans (Int.le_of_lt c) left.2.1)⟩

theorem soundMiss {e : Span SpatialProofs.Interval × Span SpatialProofs.Interval}
    {w : Span Int × Span Int} {d : Int} (hd : 0 < d)
    (left : e.1.holds d w.1) (right : e.2.holds d w.2) (g : missGuard e) :
    ¬ hit w := by
  intro claim
  rcases g with g | g
  · have h := Int.mul_lt_mul_of_pos_right g hd
    exact (Int.not_lt.mpr claim.2)
      (Int.lt_of_le_of_lt left.2.2 (Int.lt_of_lt_of_le h right.1.1))
  · have h := Int.mul_lt_mul_of_pos_right g hd
    exact (Int.not_lt.mpr claim.1)
      (Int.lt_of_le_of_lt right.2.2 (Int.lt_of_lt_of_le h left.1.1))

theorem certifyConnected {e : Evidence} {w : World} {o : Order} {r : Fin 4}
    (a : Admits e w) (f : fitting e.assembly = [o])
    (g : ∀ i, hitGuard (seam e.paint o r i)) : Connected w r := by
  have hf : o ∈ fitting e.assembly := by simp [f]
  refine ⟨o, (fitTransfer a).mpr (fitInList.mpr hf), ?_⟩
  intro i
  exact soundHit a.1 (positiveSeam a r i).1 (positiveSeam a r i).2 (g i)

theorem certifyDisconnected {e : Evidence} {w : World} {o : Order} {r : Fin 4} {i : Fin 5}
    (a : Admits e w) (f : fitting e.assembly = [o])
    (g : missGuard (seam e.paint o r i)) : ¬ Connected w r := by
  rintro ⟨actual, fit, there⟩
  have member := fitInList.mp ((fitTransfer a).mp fit)
  have eq : actual = o := by simpa [f] using member
  subst actual
  exact soundMiss a.1 (positiveSeam a r i).1 (positiveSeam a r i).2 g (there i)

end CeramicRefit
