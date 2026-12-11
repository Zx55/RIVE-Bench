import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

theorem supportIdentity (a b c s : Int) :
    (a*c+b*s)*(a*c+b*s) + (a*s-b*c)*(a*s-b*c) =
      (a*a+b*b)*(c*c+s*s) := by
  simp only [Int.add_mul, Int.mul_add, Int.sub_mul, Int.mul_sub]
  have h1 : a*c*(a*c) = a*a*(c*c) := by ac_rfl
  have h2 : b*s*(b*s) = b*b*(s*s) := by ac_rfl
  have h3 : a*s*(a*s) = a*a*(s*s) := by ac_rfl
  have h4 : b*c*(b*c) = b*b*(c*c) := by ac_rfl
  have h5 : a*c*(b*s) = a*s*(b*c) := by ac_rfl
  have h6 : b*s*(a*c) = b*c*(a*s) := by ac_rfl
  omega

theorem diagonalEnvelope (a b c s : Int) :
    (a*c+b*s)*(a*c+b*s) ≤ (a*a+b*b)*(c*c+s*s) := by
  have h := supportIdentity a b c s
  have hn : 0 ≤ (a*s-b*c)*(a*s-b*c) := by
    by_cases ht : 0 ≤ a*s-b*c
    · exact Int.mul_nonneg ht ht
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  omega

theorem interiorCounterexample :
    (9 * 3 + 9 * 4 : Int) > 10 * 5 ∧
    3 * 3 + 4 * 4 = 5 * 5 ∧ (9 : Int) < 10 := by decide

theorem squareBound {left right : Int} (nonnegative : 0 ≤ left)
    (ordered : left ≤ right) : left*left ≤ right*right :=
  Int.le_trans
    (Int.mul_le_mul_of_nonneg_right ordered nonnegative)
    (Int.mul_le_mul_of_nonneg_left ordered (by omega))

theorem clearFromImageBounds (a b cut ahi bhi clo : Int)
    (nn : 0 ≤ a ∧ 0 ≤ b ∧ 0 ≤ clo)
    (edges : a ≤ ahi ∧ b ≤ bhi ∧ clo ≤ cut)
    (gap : ahi*ahi + bhi*bhi < clo*clo) : a*a + b*b < cut*cut := by
  have first := squareBound nn.1 edges.1
  have second := squareBound nn.2.1 edges.2.1
  have opening := squareBound nn.2.2 edges.2.2
  omega

theorem blockedFromImageBounds (a b cut alo blo chi : Int)
    (nn : 0 ≤ alo ∧ 0 ≤ blo ∧ 0 ≤ cut)
    (edges : alo ≤ a ∧ blo ≤ b ∧ cut ≤ chi)
    (gap : chi*chi < alo*alo + blo*blo) : cut*cut < a*a + b*b := by
  have first := squareBound nn.1 edges.1
  have second := squareBound nn.2.1 edges.2.1
  have opening := squareBound nn.2.2 edges.2.2
  omega

end Survey
