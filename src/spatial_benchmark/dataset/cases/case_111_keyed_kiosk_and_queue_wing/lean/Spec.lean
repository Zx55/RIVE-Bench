import SpatialProofs

namespace KeyedKiosk

inductive Stud where
  | a | b | c | d
deriving DecidableEq

structure State where
  wingLo : Int
  wingHi : Int
  Afront : Int
  Ashort : Int
  AfanLo : Int
  AfanHi : Int
  Bfront : Int
  Bshort : Int
  BfanLo : Int
  BfanHi : Int
  Cfront : Int
  Cshort : Int
  CfanLo : Int
  CfanHi : Int
  Dfront : Int
  Dshort : Int
  DfanLo : Int
  DfanHi : Int
  endLoMaxA : Int
  endHiMinA : Int
  midLoA : Int
  midHiA : Int

-- An outer-face circular surface point has an unoccluded incoming ray
-- exactly when its local outward support is positive. The pre-screen sight
-- fan on both finite slab faces is connected and its y projection is an interval.
def passes (s : State) (stud : Stud) : Prop :=
  let (front, short, fanLo, fanHi) := match stud with
    | .a => (s.Afront, s.Ashort, s.AfanLo, s.AfanHi)
    | .b => (s.Bfront, s.Bshort, s.BfanLo, s.BfanHi)
    | .c => (s.Cfront, s.Cshort, s.CfanLo, s.CfanHi)
    | .d => (s.Dfront, s.Dshort, s.DfanLo, s.DfanHi)
  0 < front ∧ (0 < short ∨ fanHi < s.wingLo ∨ s.wingHi < fanLo)

instance (s : State) (stud : Stud) : Decidable (passes s stud) := by
  cases stud <;> unfold passes <;> infer_instance

def endsClearAtA (s : State) : Prop :=
  0 < s.Afront ∧ s.endLoMaxA < s.wingLo ∧ s.wingHi < s.endHiMinA

def middleBlockedAtA (s : State) : Prop :=
  0 < s.Afront ∧ s.Ashort ≤ 0 ∧ s.wingLo < s.midLoA ∧ s.midHiA < s.wingHi

end KeyedKiosk
