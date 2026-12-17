module

/-! A rectangle-free five-colouring of the 18 by 31 grid.
    Run with lean Colouring18.lean. No Mathlib or external input is needed. -/

public section

namespace Colouring18

private def rows : List (List (Fin 5)) := [
  [4,0,0,0,0,2,2,1,1,1,1,3,0,3,0,4,3,4,3,3,4,3,4,2,1,2,1,4,2,4,2],
  [4,1,1,1,1,3,3,0,0,0,0,1,2,1,2,2,4,2,4,4,2,4,2,0,3,0,3,3,4,3,4],
  [1,4,3,4,3,0,2,2,1,3,4,1,4,3,0,0,0,4,2,2,2,4,1,1,0,0,3,2,3,1,1],
  [0,4,2,2,4,3,1,0,3,4,2,4,0,1,2,1,1,3,4,3,3,0,4,1,0,2,1,2,3,0,0],
  [1,3,4,4,3,0,2,1,2,4,3,3,0,1,4,4,2,0,0,4,1,2,2,0,3,1,0,1,1,2,3],
  [0,2,4,2,4,3,1,3,0,2,4,1,2,4,0,3,4,1,1,0,4,3,3,2,1,1,0,0,0,2,3],
  [2,4,1,3,0,4,1,2,4,3,1,0,2,2,1,4,0,3,3,0,0,2,3,0,3,2,4,1,4,0,1],
  [3,4,0,1,2,0,4,4,3,0,2,3,1,0,3,1,4,2,2,1,1,2,3,2,1,4,3,4,0,0,1],
  [2,1,4,3,0,4,1,4,2,1,3,2,1,0,2,3,3,4,0,2,3,0,0,2,4,0,3,0,1,1,4],
  [3,0,4,1,2,0,4,3,4,2,0,0,3,3,1,2,2,1,4,2,3,1,1,4,3,2,1,0,1,4,0],
  [2,1,2,4,3,1,0,3,4,2,0,4,0,0,3,0,3,3,2,0,4,1,2,1,1,4,2,1,2,3,4],
  [3,0,3,2,4,1,0,4,2,1,3,1,4,2,1,2,1,3,2,4,1,3,0,0,0,3,4,3,0,4,2],
  [2,2,1,4,3,1,0,4,3,0,2,0,3,4,0,3,2,0,3,1,2,0,4,4,2,1,1,3,4,1,2],
  [3,3,0,2,4,1,0,2,4,3,1,2,1,1,4,3,2,2,1,3,0,4,1,3,4,0,0,4,2,3,0],
  [1,3,1,0,2,4,3,2,0,1,4,4,3,0,2,1,3,0,1,4,0,1,3,4,0,3,2,4,3,2,2],
  [0,2,0,3,1,2,4,1,3,4,0,2,4,3,1,2,0,0,1,1,4,2,0,1,4,3,2,2,4,3,3],
  [1,1,3,0,2,4,3,0,2,4,1,0,2,4,3,0,1,1,3,1,3,4,0,3,2,4,0,2,2,4,3],
  [0,0,2,3,1,2,4,3,1,0,4,3,1,2,4,0,1,2,0,2,0,1,4,3,2,1,4,3,3,2,4]]

/-- The cell in row `r` and column `c` of Figure 1, indexed from zero. -/
def colour (r : Fin 18) (c : Fin 31) : Fin 5 :=
  (rows.getD r.val []).getD c.val 0

private def common (r s : Fin 18) (k : Fin 5) : List (Fin 31) :=
  (List.finRange 31).filter fun j => colour r j == k && colour s j == k

set_option maxHeartbeats 20000000 in
private theorem checked :
    ∀ r s : Fin 18, r < s → ∀ k : Fin 5, (common r s k).length ≤ 1 := by
  decide +kernel

private theorem unique {a b : Fin 31} {l : List (Fin 31)}
    (h : l.length ≤ 1) (ha : a ∈ l) (hb : b ∈ l) : a = b := by
  match l with
  | [] => simp at ha
  | [_] => exact (List.eq_of_mem_singleton ha).trans (List.eq_of_mem_singleton hb).symm
  | _ :: _ :: _ => simp at h

/-- Four equal corners force a repeated row or column. -/
theorem valid (r s : Fin 18) (a b : Fin 31)
    (h₁ : colour r a = colour r b) (h₂ : colour r a = colour s a)
    (h₃ : colour r a = colour s b) : r = s ∨ a = b := by
  by_cases h : r = s
  · exact Or.inl h
  right
  rcases Fin.lt_or_lt_of_ne h with h | h
  · apply unique (checked r s h (colour r a))
    · simp [common, List.mem_finRange, ← h₂]
    · simp [common, List.mem_finRange, ← h₁, ← h₃]
  · apply unique (checked s r h (colour r a))
    · simp [common, List.mem_finRange, ← h₂]
    · simp [common, List.mem_finRange, ← h₁, ← h₃]

/-- There is a five-colouring of the 18 × 31 grid with no monochromatic rectangle. -/
theorem exists_five_colouring :
    ∃ f : Fin 18 → Fin 31 → Fin 5, ∀ r s a b,
      f r a = f r b → f r a = f s a → f r a = f s b → r = s ∨ a = b :=
  ⟨colour, valid⟩


/- The upper bound counts ordered pairs of rows, including the diagonal.
   We use finite sums from Lean core throughout. -/
private def total {n : Nat} (f : Fin n → Nat) : Nat :=
  ((List.finRange n).map f).sum

private theorem total_add {n} (f g : Fin n → Nat) :
    total (fun i => f i + g i) = total f + total g := by
  unfold total
  induction List.finRange n with
  | nil => rfl
  | cons i l ih => simp only [List.map_cons, List.sum_cons, ih]; omega

private theorem total_const (n c : Nat) :
    total (fun _ : Fin n => c) = n * c := by
  unfold total
  have helper (l : List (Fin n)) : (l.map (fun _ => c)).sum = l.length * c := by
    induction l with
    | nil => simp
    | cons i l ih => simp only [List.map_cons, List.sum_cons, ih, List.length_cons,
        Nat.add_mul, Nat.one_mul, Nat.add_comm]
  rw [helper, List.length_finRange]

private theorem total_mul {n} (a : Nat) (f : Fin n → Nat) :
    total (fun i => a * f i) = a * total f := by
  unfold total
  induction List.finRange n with
  | nil => exact (Nat.mul_zero _).symm
  | cons i l ih => simp only [List.map_cons, List.sum_cons, ih, Nat.mul_add]

private theorem total_le {n} {f g : Fin n → Nat} (h : ∀ i, f i ≤ g i) :
    total f ≤ total g := by
  unfold total
  induction List.finRange n with
  | nil => exact Nat.le_refl _
  | cons i l ih => exact Nat.add_le_add (h i) ih

private theorem interchange {m n} (f : Fin m → Fin n → Nat) :
    total (fun i => total (f i)) = total (fun j => total (fun i => f i j)) := by
  suffices h : ∀ l : List (Fin m), (l.map fun i => total (f i)).sum =
      total (fun j => (l.map fun i => f i j).sum) from h (List.finRange m)
  intro l
  induction l with
  | nil => simp only [List.map_nil, List.sum_nil, total_const, Nat.mul_zero]
  | cons i l ih => simp only [List.map_cons, List.sum_cons, ih, total_add]

private def hit (x k : Fin 5) : Nat := if x = k then 1 else 0

private theorem one_hit : ∀ x : Fin 5, total (hit x) = 1 := by decide +kernel

-- The polynomial (d − 3)(d − 4) is nonnegative for every integer d.
private theorem square_bound (d : Nat) : 7*d ≤ d*d + 12 := by
  by_cases h : 7 ≤ d
  · exact Nat.le_trans (Nat.mul_le_mul_right d h) (Nat.le_add_right _ _)
  · have small : ∀ i : Fin 7, 7*i.val ≤ i.val*i.val + 12 := by decide +kernel
    exact small ⟨d, Nat.lt_of_not_ge h⟩

-- Count ordered pairs whose entries agree, including the 18 diagonal pairs.
private theorem column_bound (v : Fin 18 → Fin 5) :
    66 ≤ total (fun k : Fin 5 => total (fun r => total
      (fun s => hit (v r) k * hit (v s) k))) := by
  let d := fun k : Fin 5 => total (fun r => hit (v r) k)
  have sum_d : total d = 18 := by
    unfold d
    rw [interchange (fun k r => hit (v r) k)]
    simp only [one_hit, total_const, Nat.mul_one]
  have sq (k : Fin 5) :
      total (fun r => total (fun s => hit (v r) k * hit (v s) k)) = d k * d k := by
    simp only [total_mul]
    change total (fun r => hit (v r) k * d k) = _
    simp only [Nat.mul_comm _ (d k), total_mul]
    rfl
  simp only [sq]
  have h := total_le (fun k => square_bound (d k))
  rw [total_mul, sum_d, total_add, total_const] at h
  omega

-- A fixed colour cannot occur on two distinct columns of the same row pair.
private theorem one_column {n} (g : Fin n → Nat) (unit : ∀ j, g j ≤ 1)
    (unique : ∀ i j, g i ≠ 0 → g j ≠ 0 → i = j) : total g ≤ 1 := by
  have helper (l : List (Fin n)) (h : l.Nodup) : (l.map g).sum ≤ 1 := by
    induction l with
    | nil => exact Nat.zero_le _
    | cons i l ih =>
      obtain ⟨no, rest⟩ := List.nodup_cons.mp h
      rw [List.map_cons, List.sum_cons]
      by_cases gi : g i = 0
      · rw [gi, Nat.zero_add]
        exact ih rest
      have allzero : ∀ j ∈ l, g j = 0 := by
        intro j hj
        exact Classical.byContradiction fun gj => no ((unique i j gi gj).symm ▸ hj)
      have zero : (l.map g).sum = 0 := by
        clear ih rest no h
        induction l with
        | nil => rfl
        | cons j l ih =>
          rw [List.map_cons, List.sum_cons, allzero j (by simp), Nat.zero_add]
          exact ih (fun k hk => allzero k (by simp [hk]))
      rw [zero, Nat.add_zero]
      exact unit i
  exact helper _ (List.nodup_finRange n)

/-- Every rectangle-free five-colouring with 18 rows has at most 31 columns. -/
theorem width_bound {n : Nat} (f : Fin 18 → Fin n → Fin 5)
    (valid : ∀ r s a b, f r a = f r b → f r a = f s a → f r a = f s b →
      r = s ∨ a = b) : n ≤ 31 := by
  let agree := fun (r s : Fin 18) (j : Fin n) (k : Fin 5) =>
    hit (f r j) k * hit (f s j) k
  -- Each pair of distinct rows agrees at most five times.
  have per_pair (r s : Fin 18) :
      total (fun j => total (agree r s j)) ≤
        n * (if r = s then 1 else 0) + (if r = s then 0 else 5) := by
    by_cases eq : r = s
    · subst s
      have self : ∀ x : Fin 5, total (fun k => hit x k * hit x k) = 1 := by decide +kernel
      simp only [agree, self, total_const, Nat.mul_one, ite_true, Nat.add_zero, Nat.le_refl]
    · rw [interchange (agree r s)]
      have each (k : Fin 5) : total (fun j => agree r s j k) ≤ 1 := by
        apply one_column
        · intro j
          unfold agree hit
          split <;> split <;> decide
        · intro a b ha hb
          have hits : ∀ x y k, hit x k * hit y k ≠ 0 → x = k ∧ y = k := by decide +kernel
          have ha := hits _ _ _ ha
          have hb := hits _ _ _ hb
          exact (valid r s a b (ha.1.trans hb.1.symm) (ha.1.trans ha.2.symm)
            (ha.1.trans hb.2.symm)).resolve_left eq
      have h := total_le each
      rw [total_const] at h
      simpa [eq] using h
  -- A row agrees with itself n times and with 17 other rows at most 85 times.
  have per_row (r : Fin 18) : total (fun s => total (fun j => total (agree r s j))) ≤
      n + 85 := by
    have diag : ∀ r : Fin 18, total (fun s => if r = s then 1 else 0) = 1 := by decide +kernel
    have off : ∀ r : Fin 18, total (fun s => if r = s then 0 else 5) = 85 := by decide +kernel
    have h := total_le (per_pair r)
    rw [total_add, total_mul, diag, off, Nat.mul_one] at h
    exact h
  have upper := total_le per_row
  rw [total_const] at upper
  have lower := total_le (fun j => column_bound (fun r => f r j))
  rw [total_const] at lower
  -- Sum in the order row, row, column, colour on both sides.
  have shift (j : Fin n) : total (fun k => total (fun r => total (fun s => agree r s j k))) =
      total (fun r => total (fun s => total (agree r s j))) := by
    rw [interchange (fun k r => total (fun s => agree r s j k))]
    exact congrArg total (funext fun r => interchange (fun k s => agree r s j k))
  change n * 66 ≤ total (fun j => total (fun k => total (fun r =>
      total (fun s => agree r s j k)))) at lower
  simp only [shift] at lower
  rw [interchange (fun j r => total (fun s => total (agree r s j)))] at lower
  have swap (r : Fin 18) := interchange (fun j s => total (agree r s j))
  simp only [swap] at lower
  omega

#print axioms exists_five_colouring
#print axioms width_bound

end Colouring18
