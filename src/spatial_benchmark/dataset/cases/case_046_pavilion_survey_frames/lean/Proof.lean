import Spec

namespace PavilionSurvey

set_option maxHeartbeats 4000000

theorem crossed_volume_formula (t : Four) (bottom : t.b.z = t.a.z) (top : t.d.z = t.c.z) :
    t.volume = (Cross.mk (t.b.x-t.a.x) (t.b.y-t.a.y)
      (t.d.x-t.c.x) (t.d.y-t.c.y) (t.c.z-t.a.z)).volume := by
  simp [Four.volume, Cross.volume, Vec.sub, det, bottom, top, Int.mul_sub, Int.sub_mul,
    Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

theorem level_volume_formula (t : Four) (b : t.b.z = t.a.z) (c : t.c.z = t.a.z) :
    t.volume = planarArea t.a t.b t.c * (t.d.z-t.a.z) := by
  simp [Four.volume, planarArea, Vec.sub, det, b, c, Int.mul_sub, Int.sub_mul,
    Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega


def gram (a b c : Vec) : List Int := [dot a a,dot b b,dot c c,dot a b,dot a c,dot b c]

theorem separation (a b : Vec) : distance a b = dot a a + dot b b - 2*dot a b := by
  simp only [distance, dot, Vec.sub, Int.sub_mul, Int.mul_sub, Int.mul_add, Int.mul_comm]
  omega

theorem differenceIdentity (v a b : Vec) : (a.sub v).sub (b.sub v) = a.sub b := by
  have hx : a.x - v.x - (b.x - v.x) = a.x-b.x := by omega
  have hy : a.y - v.y - (b.y - v.y) = a.y-b.y := by omega
  have hz : a.z - v.z - (b.z - v.z) = a.z-b.z := by omega
  simp [Vec.sub, hx, hy, hz]

theorem centeredDistance (v a b : Vec) :
    distance a b = dot (a.sub v) (a.sub v) + dot (b.sub v) (b.sub v) - 2*dot (a.sub v) (b.sub v) := by
  have h := separation (a.sub v) (b.sub v)
  rwa [distance, differenceIdentity] at h

theorem gram_from_distances {a b : Four} (same : distances a = distances b) :
    gram (a.b.sub a.a) (a.c.sub a.a) (a.d.sub a.a) =
      gram (b.b.sub b.a) (b.c.sub b.a) (b.d.sub b.a) := by
  have e1 := centeredDistance a.a a.b a.c
  have e2 := centeredDistance a.a a.b a.d
  have e3 := centeredDistance a.a a.c a.d
  have f1 := centeredDistance b.a b.b b.c
  have f2 := centeredDistance b.a b.b b.d
  have f3 := centeredDistance b.a b.c b.d
  simp [distances] at same
  rcases same with ⟨aa,bb,cc,ab,ac,bc⟩
  simp only [distance] at aa bb cc
  simp [gram]
  exact ⟨aa,bb,cc,by omega,by omega,by omega⟩

def gramForm (u v : Vec) (g00 g11 g22 g01 g02 g12 : Int) : Int :=
  u.x*v.x*g00+u.y*v.y*g11+u.z*v.z*g22+
    (u.x*v.y+u.y*v.x)*g01+(u.x*v.z+u.z*v.x)*g02+(u.y*v.z+u.z*v.y)*g12

theorem combinationDot (a : Four) (u v : Vec) :
    let p := a.b.sub a.a
    let q := a.c.sub a.a
    let r := a.d.sub a.a
    dot (combination a u) (combination a v) = gramForm u v (dot p p) (dot q q) (dot r r) (dot p q) (dot p r) (dot q r) := by
  dsimp only [combination, dot, gramForm]
  simp only [Int.mul_add, Int.add_mul, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

theorem map_preserves_dot {a b : Four} (same : distances a = distances b) (u v : Vec) :
    dot (combination a u) (combination a v) = dot (combination b u) (combination b v) := by
  have h := gram_from_distances same
  simp [gram] at h
  rcases h with ⟨a0,a1,a2,a3,a4,a5⟩
  rw [combinationDot a u v, combinationDot b u v]
  rw [a0,a1,a2,a3,a4,a5]

theorem proper_of_metric_and_sign {a b : Four} (h : distances a = distances b)
    (sign : 0 < a.volume*b.volume) : ProperRigid a b := by
  have ha : a.volume ≠ 0 := by
    intro z
    rw [z, Int.zero_mul] at sign
    omega
  have hb : b.volume ≠ 0 := by
    intro z
    rw [z, Int.mul_zero] at sign
    omega
  exact ⟨ha,hb,map_preserves_dot h,sign⟩

theorem improper_of_sign {a b : Four} (h : a.volume*b.volume ≤ 0) : ¬ ProperRigid a b := by
  intro t
  exact (Int.not_lt.mpr h) t.2.2.2

theorem posScale_pos {a b : Int} (h : PosScale a b) (pos : 0 < b) : 0 < a := by
  rcases h with ⟨m,n,hm,hn,e⟩
  have good := Int.mul_pos hn pos
  rw [← e] at good
  by_cases hp : 0 < a
  · exact hp
  · have impossible := Int.mul_nonpos_of_nonneg_of_nonpos (Int.le_of_lt hm) (by omega : a ≤ 0)
    omega

theorem posScale_neg {a b : Int} (h : PosScale a b) (neg : b < 0) : a < 0 := by
  rcases h with ⟨m,n,hm,hn,e⟩
  have bad := Int.mul_neg_of_pos_of_neg hn neg
  rw [← e] at bad
  by_cases hp : a < 0
  · exact hp
  · have impossible := Int.mul_nonneg (Int.le_of_lt hm) (by omega : 0 ≤ a)
    omega

def baseBearings : Bearings := ⟨true,true,true,false⟩
def reflectedUpper : Bearings := ⟨true,true,false,true⟩
def reflectedLower : Bearings := ⟨false,false,true,false⟩

theorem baseCross {v : Cross} (h : baseBearings.fit v) : 0 < v.volume := by
  rcases h with ⟨lx,ly,ux,uy,dz⟩
  have positive := Int.mul_pos ly ux
  have negative := Int.mul_neg_of_pos_of_neg lx uy
  exact Int.mul_pos dz (by omega : 0 < v.lowerY*v.upperX-v.lowerX*v.upperY)

theorem upperCross {v : Cross} (h : reflectedUpper.fit v) : v.volume < 0 := by
  rcases h with ⟨lx,ly,ux,uy,dz⟩
  have first := Int.mul_neg_of_pos_of_neg ly ux
  have second := Int.mul_pos lx uy
  exact Int.mul_neg_of_pos_of_neg dz (by omega : v.lowerY*v.upperX-v.lowerX*v.upperY < 0)

theorem lowerCross {v : Cross} (h : reflectedLower.fit v) : v.volume < 0 := by
  rcases h with ⟨lx,ly,ux,uy,dz⟩
  have first := Int.mul_neg_of_neg_of_pos ly ux
  have second := Int.mul_pos_of_neg_of_neg lx uy
  exact Int.mul_neg_of_pos_of_neg dz (by omega : v.lowerY*v.upperX-v.lowerX*v.upperY < 0)

def distinctEdges (t : PhotoTriangle) : Prop :=
  if t.towardRight then
    t.pivot.x.hi < t.next.x.lo ∧ t.pivot.x.hi < t.tail.x.lo ∧
      t.next.y.hi < t.pivot.y.lo ∧ t.pivot.y.hi < t.tail.y.lo
  else
    t.next.x.hi < t.pivot.x.lo ∧ t.tail.x.hi < t.pivot.x.lo ∧
      t.pivot.y.hi < t.next.y.lo ∧ t.tail.y.hi < t.pivot.y.lo

instance (t : PhotoTriangle) : Decidable (distinctEdges t) := by
  unfold distinctEdges
  split <;> infer_instance

theorem positiveTriangle {t : PhotoTriangle} {p q r : Vec} (obs : distinctEdges t)
    (hp : t.pivot.fit p) (hq : t.next.fit q) (hr : t.tail.fit r) : 0 < planarArea p q r := by
  rcases hp with ⟨px,py⟩
  rcases hq with ⟨qx,qy⟩
  rcases hr with ⟨rx,ry⟩
  unfold Band.fit at px py qx qy rx ry
  unfold distinctEdges at obs
  unfold planarArea
  split at obs
  · have p1 := Int.mul_pos (by omega : 0 < q.x-p.x) (by omega : 0 < r.y-p.y)
    have p2 := Int.mul_neg_of_neg_of_pos (by omega : q.y-p.y < 0) (by omega : 0 < r.x-p.x)
    omega
  · have p1 := Int.mul_pos_of_neg_of_neg (by omega : q.x-p.x < 0) (by omega : r.y-p.y < 0)
    have p2 := Int.mul_neg_of_pos_of_neg (by omega : 0 < q.y-p.y) (by omega : r.x-p.x < 0)
    omega

theorem observed_positive {f : FramePhoto} {t : Four} (read : distinctEdges f.triangle)
    (seen : f.observe t) : 0 < (f.order.apply t).volume := by
  rcases seen with ⟨p,q,r,rise,hp,hq,hr,high,scale⟩
  exact posScale_pos scale (Int.mul_pos (positiveTriangle read hp hq hr) high)

theorem pos_prod {a b : Int} (ha : 0 < a) (hb : 0 < b) : 0 < a*b := Int.mul_pos ha hb

theorem neg_prod {a b : Int} (ha : a < 0) (hb : b < 0) : 0 < a*b := Int.mul_pos_of_neg_of_neg ha hb

end PavilionSurvey
