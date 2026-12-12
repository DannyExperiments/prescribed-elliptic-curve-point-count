import Std

/-!
Two concrete Hasse-interval uniqueness arguments and exact modular traces.
The link from the modular formula to the elliptic-curve group and the
application of Hasse's theorem are supplied by the accompanying paper.
-/

namespace PointCount

def target : Nat := 1246400380200370128814080

def gap (x y : Nat) : Nat := x - y + (y - x)
def InHasse (p m : Nat) : Prop := gap m (p + 1) * gap m (p + 1) ≤ 4 * p

theorem uniqueness {p n m d r : Nat}
    (hm : InHasse p m) (hn : InHasse p n)
    (hmul : d ∣ m) (hnul : d ∣ n)
    (upper : 4*p < r*r) (separation : 2*r < d) : m = n := by
  have close : ∀ x, InHasse p x → gap x (p+1) < r := by
    intro x hx
    apply Nat.lt_of_not_ge
    intro h
    exact Nat.not_le_of_gt upper (Nat.le_trans (Nat.mul_le_mul h h) hx)
  have cm := close m hm
  have cn := close n hn
  unfold gap at cm cn
  obtain ⟨u,rfl⟩ := hmul
  obtain ⟨v,rfl⟩ := hnul
  have separated : ∀ a b : Nat, a < b → d*a + d ≤ d*b := by
    intro a b h
    rw [← Nat.mul_succ]
    exact Nat.mul_le_mul_left d h
  rcases Nat.lt_trichotomy u v with lt | eq | gt
  · have h := separated u v lt
    omega
  · rw [eq]
  · have h := separated v u gt
    omega

structure Sample where
  p : Nat
  a : Nat
  b : Nat
  x : Nat
  y : Nat
  k : Nat
  lastX : Nat
  sf : Nat
  squareRoot : Nat

def first : Sample :=
  ⟨1246400380199855369364361, 254365658808815726825825, 137433509973285836744176,
    758373767428966020354726, 452228262787791016364807, 59,
    369459090163994897659194, 8195528176606672408295, 24⟩

def second : Sample :=
  ⟨1246400380199720559637093, 700721911132024957041717, 336858892574731895449235,
    658429586069948214502530, 336422518324522973424929, 60,
    1051947659764732884433737, 31692093091032033656279, 12⟩

/-- Check a projective x-doubling chain, requiring nonzero denominators
through the last finite point. The next doubling must give infinity. -/
def traceOK (c : Sample) : Nat → Nat → Nat → Bool
  | 0, _, _ => false
  | steps+1, x, z =>
    let u := (x*x + c.p - (c.b*z*z % c.p)) % c.p
    let xn := u*u % c.p
    let zn := 4*x*z*(x*x + c.a*x*z + c.b*z*z) % c.p
    z != 0 && (if steps == 0 then
       x == c.lastX*z % c.p && zn == 0 && xn != 0
     else traceOK c steps xn zn)

def checks (c : Sample) : Bool :=
  let t := gap target (c.p+1)
  c.p > 2^80 && c.sf > 2^72 &&
  t*t + c.squareRoot*c.squareRoot*c.sf == 4*c.p &&
  c.b % c.p != 0 && (c.a*c.a) % c.p != 4*c.b % c.p &&
  c.y*c.y % c.p == c.x*(c.x*c.x + c.a*c.x + c.b) % c.p &&
  c.x < c.p && c.y < c.p && traceOK c c.k c.x 1

set_option maxRecDepth 10000
set_option maxHeartbeats 2000000

theorem firstTrace : checks first = true := by decide +kernel
theorem secondTrace : checks second = true := by decide +kernel

theorem firstCount (m : Nat) (h : InHasse first.p m) (div : 2^first.k ∣ m) :
    m = target := by
  apply uniqueness (r := 2233000000000) h _ div
  all_goals try unfold InHasse
  all_goals decide +kernel

theorem secondCount (m : Nat) (h : InHasse second.p m) (div : 2^second.k ∣ m) :
    m = target := by
  apply uniqueness (r := 2233000000000) h _ div
  all_goals try unfold InHasse
  all_goals decide +kernel

end PointCount
