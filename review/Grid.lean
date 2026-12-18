import Init

/- A span owns the slots [lo, hi). Use the edited axis as the first coordinate.
   For a row operation transpose the coordinates. Empty intervals represent
   deleted cells. A label denotes one original cell, including its content. -/
namespace SecureDocGrid

structure Span where
  lo : Nat
  hi : Nat

def Span.covers (s : Span) (i : Nat) : Prop := s.lo ≤ i ∧ i < s.hi
def compress (k b : Nat) := if b ≤ k then b else b - 1
def oldSlot (k x : Nat) := if x < k then x else x + 1
def Span.cut (s : Span) (k : Nat) : Span := ⟨compress k s.lo, compress k s.hi⟩

theorem cut_iff (s : Span) (k x : Nat) :
    (s.cut k).covers x ↔ s.covers (oldSlot k x) := by
  simp only [Span.cut, Span.covers, compress, oldSlot]
  split <;> split <;> split <;> omega

theorem removed_exactly (s : Span) (k : Nat) (positive : s.lo < s.hi) :
    (s.cut k).hi ≤ (s.cut k).lo ↔ s.lo = k ∧ s.hi = k + 1 := by
  simp only [Span.cut, compress]
  split <;> split <;> omega

theorem shrink_exactly_one (s : Span) (k : Nat) (inside : s.covers k) :
    (s.cut k).hi - (s.cut k).lo + 1 = s.hi - s.lo := by
  unfold Span.covers at inside
  simp only [Span.cut, compress]
  split <;> split <;> omega

theorem surviving_anchor (s : Span) (k : Nat) (origin : s.lo = k) (more : k + 1 < s.hi) :
    (s.cut k).lo = k ∧ (s.cut k).covers k := by
  rw [cut_iff]
  simp only [Span.cut, compress, Span.covers, oldSlot]
  split <;> split <;> omega

structure Box where
  axis : Span
  other : Span

def Box.owns (b : Box) (x y : Nat) : Prop := b.axis.covers x ∧ b.other.covers y
def Box.cut (b : Box) (k : Nat) : Box := ⟨b.axis.cut k, b.other⟩

def Tiling {Id : Type} (cells : Id → Box) (w h : Nat) : Prop :=
  ∀ x y, x < w → y < h →
    ∃ c, (cells c).owns x y ∧ ∀ d, (cells d).owns x y → d = c

theorem same_label (b : Box) (k x y : Nat) :
    (b.cut k).owns x y ↔ b.owns (oldSlot k x) y := by
  simp only [Box.owns, Box.cut, cut_iff]

theorem cut_tiling {Id : Type} (cells : Id → Box) (w h k : Nat) (valid : Tiling cells w h)
    (_inside : k < w) : Tiling (fun c => (cells c).cut k) (w - 1) h := by
  intro x y hx hy
  have bound : oldSlot k x < w := by unfold oldSlot; split <;> omega
  obtain ⟨c, hc, unique⟩ := valid (oldSlot k x) y bound hy
  exact ⟨c, (same_label _ _ _ _).mpr hc, fun d hd => unique d ((same_label _ _ _ _).mp hd)⟩

-- Insertion widens crossing cells. Only the unowned part of the inserted stripe
-- receives new cells. Re-deleting that stripe restores each original label.
def Span.insert (s : Span) (k : Nat) : Span :=
  ⟨if s.lo < k then s.lo else s.lo + 1, if s.hi ≤ k then s.hi else s.hi + 1⟩

theorem insert_crossing (s : Span) (k : Nat) :
    (s.insert k).covers k ↔ s.lo < k ∧ k < s.hi := by
  simp only [Span.insert, Span.covers]
  split <;> split <;> omega

theorem insert_cut (s : Span) (k : Nat) : (s.insert k).cut k = s := by
  cases s with
  | mk lo hi =>
    simp only [Span.insert, Span.cut, compress, Span.mk.injEq]
    (repeat' split) <;> omega

theorem insert_keeps_all (s : Span) (k x : Nat) :
    (s.insert k).covers (oldSlot k x) ↔ s.covers x := by
  rw [← cut_iff, insert_cut]

theorem header_example : (Span.mk 0 2).cut 1 = Span.mk 0 1 ∧
    (Span.mk 0 1).cut 1 = Span.mk 0 1 ∧ (Span.mk 1 2).cut 1 = Span.mk 1 1 := by
  exact ⟨rfl,rfl,rfl⟩

#print axioms cut_iff
#print axioms removed_exactly
#print axioms shrink_exactly_one
#print axioms surviving_anchor
#print axioms same_label
#print axioms cut_tiling
#print axioms insert_crossing
#print axioms insert_cut
#print axioms insert_keeps_all
#print axioms header_example
-- No cell can claim a slot outside the nominal grid, including after a cut.
def ExactTiling {Id : Type} (cells : Id → Box) (w h : Nat) : Prop :=
  Tiling cells w h ∧ ∀ c x y, (cells c).owns x y → x < w ∧ y < h

theorem oldSlot_bound (w k x : Nat) (inside : k < w) :
    oldSlot k x < w ↔ x < w - 1 := by
  unfold oldSlot
  split <;> omega

theorem exact_cut {Id : Type} (cells : Id → Box) (w h k : Nat)
    (valid : ExactTiling cells w h) (inside : k < w) :
    ExactTiling (fun c => (cells c).cut k) (w - 1) h := by
  refine ⟨cut_tiling cells w h k valid.1 inside, ?_⟩
  intro c x y owned
  have bound := valid.2 c _ _ ((same_label _ _ _ _).mp owned)
  exact ⟨(oldSlot_bound _ _ _ inside).mp bound.1, bound.2⟩

-- A fresh unit cell is created only on an uncovered slot of the new stripe.
-- Left labels are old cells. Right labels index the fresh cells by row.
def Wide {Id : Type} (cells : Id → Box) (k : Nat) (c : Id) : Box :=
  ⟨(cells c).axis.insert k, (cells c).other⟩

noncomputable def Expanded {Id : Type} (cells : Id → Box) (k h : Nat) : Sum Id Nat → Box
  | .inl c => Wide cells k c
  | .inr y => by
    classical
    exact if y < h ∧ ¬ ∃ c, (Wide cells k c).owns k y
          then ⟨⟨k,k+1⟩,⟨y,y+1⟩⟩ else ⟨⟨0,0⟩,⟨0,0⟩⟩

theorem fresh_iff {Id : Type} (cells : Id → Box) (k h r x y : Nat) :
    (Expanded cells k h (.inr r)).owns x y ↔
      x = k ∧ y = r ∧ r < h ∧ ¬ ∃ c, (Wide cells k c).owns k r := by
  simp only [Expanded]
  split <;> simp only [Box.owns, Span.covers] at * <;> grind

theorem unique_wide {Id : Type} (cells : Id → Box) (w h k y : Nat)
    (valid : Tiling cells w h) (inside : k ≤ w) (hy : y < h) (a b : Id)
    (ha : (Wide cells k a).owns k y) (hb : (Wide cells k b).owns k y) : a = b := by
  have old (c : Id) (hc : (Wide cells k c).owns k y) :
      k - 1 < w ∧ (cells c).owns (k-1) y := by
    have hh := (insert_crossing _ _).mp hc.1
    exact ⟨by omega, ⟨by unfold Span.covers; omega, hc.2⟩⟩
  have ⟨_, _, one⟩ := valid (k-1) y (old a ha).1 hy
  exact (one a (old a ha).2).trans (one b (old b hb).2).symm

theorem insert_tiling {Id : Type} (cells : Id → Box) (w h k : Nat)
    (valid : Tiling cells w h) (inside : k ≤ w) :
    Tiling (Expanded cells k h) (w+1) h := by
  intro x y hx hy
  by_cases onStripe : x = k
  · subst x
    by_cases covered : ∃ c, (Wide cells k c).owns k y
    · obtain ⟨c,hc⟩ := covered
      refine ⟨.inl c,hc,?_⟩
      rintro (d | r) hd
      · exact congrArg Sum.inl (unique_wide cells w h k y valid inside hy d c hd hc)
      · obtain ⟨_,rfl,_,hn⟩ := (fresh_iff _ _ _ _ _ _).mp hd
        exact (hn ⟨c,hc⟩).elim
    · refine ⟨.inr y,(fresh_iff _ _ _ _ _ _).mpr ⟨rfl,rfl,hy,covered⟩,?_⟩
      rintro (d | r) hd
      · exact (covered ⟨d,hd⟩).elim
      · exact congrArg Sum.inr ((fresh_iff _ _ _ _ _ _).mp hd).2.1.symm
  · let z := compress k x
    have hz : z < w := by unfold z compress; split <;> omega
    have eq : oldSlot k z = x := by unfold oldSlot z compress; (repeat' split) <;> omega
    have keep (c : Id) : (Expanded cells k h (.inl c)).owns x y ↔ (cells c).owns z y := by
      conv => lhs; rw [← eq]
      simp only [Expanded, Wide, Box.owns, insert_keeps_all]
    obtain ⟨c,hc,one⟩ := valid z y hz hy
    refine ⟨.inl c,(keep c).mpr hc,?_⟩
    rintro (d | r) hd
    · exact congrArg Sum.inl (one d ((keep d).mp hd))
    · exact (onStripe ((fresh_iff _ _ _ _ _ _).mp hd).1).elim

#print axioms oldSlot_bound
#print axioms exact_cut
#print axioms fresh_iff
#print axioms unique_wide
#print axioms insert_tiling
end SecureDocGrid
