"""Emit an individual Lean verdict for each option."""


def option_name(prefix: str, letter: str) -> str:
    return f"{prefix}_option_{letter.lower()}"


def determined_option_proofs(
    prefix: str,
    world_type: str,
    admissible: str,
    geometric: dict[str, tuple[str, str]],
    answer: str,
    insufficient: str,
) -> list[str]:
    """Prove each geometric verdict and rule out evidence insufficiency."""
    proofs = []
    cases = []
    for letter, (predicate, body) in geometric.items():
        name = option_name(prefix, letter)
        proposition = f"{predicate} world"
        if letter != answer:
            proposition = f"¬ ({proposition})"
        proofs.append(
            f"theorem {name} (world : {world_type}) (seen : {admissible} world) :\n"
            f"    {proposition} := by\n{body}\n#print axioms {name}\n"
        )
        left = f"{name} left leftSeen"
        right = f"{name} right rightSeen"
        if letter == answer:
            cases.append(f"  · exact ⟨fun _ => {right}, fun _ => {left}⟩")
        else:
            cases.append(
                f"  · exact ⟨fun h => False.elim ({left} h), "
                f"fun h => False.elim ({right} h)⟩"
            )

    name = option_name(prefix, insufficient)
    predicates = ", ".join(predicate for predicate, _ in geometric.values())
    branches = " | ".join("rfl" for _ in cases)
    proofs.append(
        f"""theorem {name} : ¬ OptionsUnderdetermined {admissible} [{predicates}] := by
  apply stableOptions
  intro left right leftSeen rightSeen option member
  simp only [List.mem_cons, List.not_mem_nil, or_false] at member
  rcases member with {branches}
"""
        + "\n".join(cases)
        + f"\n#print axioms {name}\n"
    )
    return proofs
