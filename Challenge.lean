module

/-!
# A rectangle-free five-colouring of the 18 × 31 grid

A rectangle is the product of two distinct rows and two distinct columns.
The three equalities below say that all four corners have the same colour.
The conclusion forces one of the two pairs of indices to coincide.
-/

namespace Colouring18

/-- There is a five-colouring of the 18 × 31 grid with no monochromatic rectangle. -/
public theorem exists_five_colouring :
    ∃ f : Fin 18 → Fin 31 → Fin 5, ∀ r s a b,
      f r a = f r b → f r a = f s a → f r a = f s b → r = s ∨ a = b := by
  sorry

/-- Every rectangle-free five-colouring with 18 rows has at most 31 columns. -/
public theorem width_bound {n : Nat} (f : Fin 18 → Fin n → Fin 5)
    (valid : ∀ r s a b, f r a = f r b → f r a = f s a → f r a = f s b →
      r = s ∨ a = b) : n ≤ 31 := by
  sorry

end Colouring18
