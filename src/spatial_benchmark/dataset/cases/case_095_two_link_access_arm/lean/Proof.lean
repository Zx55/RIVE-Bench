import Spec

namespace AccessArm

theorem branchAgnosticExclusion {x : Candidate}
    (first : x.belowBranch ≤ 0) (second : x.aboveBranch ≤ 0) : ¬ Fits x := by
  unfold Fits
  omega

end AccessArm
