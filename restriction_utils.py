"""Simple exact matching on linear DNA, written for easy explanation."""

# The slash marks the top-strand cleavage boundary within each site.
# All three recognition sequences are reverse-complement palindromes.
ENZYMES = {"EcoRI": "G/AATTC", "BamHI": "G/GATCC", "HindIII": "A/AGCTT"}
EXAMPLE = "AAA" + "GAATTC" + "TT" + "GGATCC" + "AA" + "AAGCTT"


def clean_sequence(raw):
    """Remove whitespace, uppercase and reject unsupported characters."""
    sequence = "".join(raw.split()).upper()
    if not sequence:
        raise ValueError("Enter a DNA sequence first.")
    invalid = sorted(set(sequence) - set("ATGC"))
    if invalid:
        raise ValueError("Only A, T, G and C are allowed. Invalid: " + ", ".join(repr(c) for c in invalid))
    return sequence


def find_sites(raw, selected_enzymes):
    """Return every matching site using 1-based, inclusive positions."""
    sequence = clean_sequence(raw)
    matches = []
    for enzyme in selected_enzymes:
        if enzyme not in ENZYMES:
            raise ValueError("Unsupported enzyme: " + str(enzyme))
        cut_pattern = ENZYMES[enzyme]
        site = cut_pattern.replace("/", "")
        cut_offset = cut_pattern.index("/")

        # Slide a window one base at a time, including overlapping matches.
        for i in range(len(sequence) - len(site) + 1):
            if sequence[i:i + len(site)] == site:
                matches.append({
                    "Enzyme": enzyme,
                    "Recognition site": site,
                    "Start (1-based)": i + 1,
                    "End (inclusive)": i + len(site),
                    "Top-strand cut after base": i + cut_offset,
                })
    return sorted(matches, key=lambda row: (row["Start (1-based)"], row["Enzyme"]))
