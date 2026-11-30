# Simple DNA Restriction-Site Finder

Mini Project 5 - Recombinant DNA Technology

## What the project does

This local Streamlit application finds the recognition sites of three restriction enzymes in a linear DNA sequence. It reports the enzyme, recognition sequence, 1-based start and inclusive end positions, and the cleavage boundary on the supplied top strand. It also displays a count for each selected enzyme and provides a TXT report.

The code deliberately uses ordinary dictionaries, loops, string slicing and lists. There is no external API, database, regular-expression engine or bioinformatics dependency. Streamlit supplies the interface.

## Setup on Windows

Extract this folder and open it in VS Code. In a terminal opened **inside RestrictionSiteFinder**, run these commands one at a time:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If `python` or `py` is not available, this is the working bundled Python path found on your computer during the previous project. Use it instead of the first command:

```powershell
& "C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" -m venv .venv
```

Then run the installation and launch commands above. The bundled path can change after app updates; a regular Python 3.11+ installation is a more portable option. Initial dependency installation requires internet. Analysis works offline after installation. Keep the terminal running and open http://127.0.0.1:8501/. If another Streamlit app is already using that port, stop it with Ctrl+C or add `--server.port 8502` and open the address printed by the server.

## Included enzymes

| Enzyme | Recognition sequence | Top-strand cleavage |
|---|---|---|
| EcoRI | GAATTC | G/AATTC |
| BamHI | GGATCC | G/GATCC |
| HindIII | AAGCTT | A/AGCTT |

The slash denotes a boundary between bases; it is not part of the DNA input. These recognition sequences are reverse-complement palindromes. For these three enzymes, searching the supplied 5' to 3' strand also identifies the corresponding double-stranded sites without a separate reverse-strand scan.

Source: [New England Biolabs enzyme recognition table](https://www.neb.com/en/tools-and-resources/usage-guidelines/restriction-enzymes-for-droplet-digital-pcr).

## Demonstration example

```text
AAAGAATTCTTGGATCCAAAAGCTT
```

This sequence has **25 bases**.

| Enzyme | Start | End | Top-strand cut after base |
|---|---:|---:|---:|
| EcoRI | 4 | 9 | 4 |
| BamHI | 12 | 17 | 12 |
| HindIII | 20 | 25 | 20 |

Positions are **1-based and inclusive**. EcoRI begins at base 4; its top-strand cut lies between bases 4 and 5. Here the start number and cut-after number happen to match because all three included enzymes cut after the first base of their recognition site. Those numbers describe different concepts.

## Explain the code to your professor

### 1. `ENZYMES`: a dictionary

```python
ENZYMES = {"EcoRI": "G/AATTC", "BamHI": "G/GATCC", "HindIII": "A/AGCTT"}
```

The keys are enzyme names. The values store known recognition sequences and the top-strand cleavage boundary. The program searches a user's DNA; it does not discover new enzyme recognition sequences.

### 2. Normalize and validate

```python
sequence = "".join(raw.split()).upper()
invalid = sorted(set(sequence) - set("ATGC"))
```

`split()` separates the input on whitespace. `join()` combines the pieces without spaces. `upper()` standardizes lowercase letters. Set subtraction identifies characters outside A/T/G/C. An empty sequence or invalid characters cause a `ValueError`, which the interface displays as a clear message. Invalid letters are never silently removed.

### 3. Read the recognition sequence and cut offset

```python
site = cut_pattern.replace("/", "")
cut_offset = cut_pattern.index("/")
```

For `G/AATTC`, `site` is `GAATTC`. The slash index is 1, meaning the cleavage boundary comes after the first base in that recognition sequence.

### 4. Slide a window across the DNA

```python
for i in range(len(sequence) - len(site) + 1):
    if sequence[i:i + len(site)] == site:
        # Save this match.
```

The slice selects a DNA segment of the same length as the recognition site. The loop moves that segment one base at a time and compares it with the site. A 25-base input and a 6-base recognition site have 20 possible starting positions: `25 - 6 + 1`.

The `+1` in the loop includes the final possible starting position. Incrementing by one also allows overlapping matches. The running time is approximately O(E × N × M), where E is the number of enzymes, N is DNA length and M is recognition-site length. Here E and M are small fixed values, so runtime grows approximately linearly with DNA length.

### 5. Convert positions

```python
start = i + 1
end = i + len(site)
cut_after = i + cut_offset
```

Python indexes from zero. Sequence coordinates displayed to users start from one. The end position is inclusive. `cut_after` counts how many bases of the supplied sequence lie before the top-strand cleavage boundary.

### 6. Display the results

`app.py` passes the sequence and selected enzyme names to `find_sites()`. The function returns a list of dictionaries. Streamlit displays the list as a results table. A second table counts matches per enzyme, including enzymes with zero matches.

The interface checks that at least one enzyme is selected, handles errors, and creates a downloadable TXT report. It calculates on button click and hides old results when other inputs change.

## Live demonstration

1. Explain that restriction enzymes recognize particular DNA sequences.
2. Select Load Example, then Find Restriction Sites.
3. Show the 25-base sequence and three matches at positions 4, 12 and 20.
4. Select only EcoRI and search again to demonstrate enzyme filtering.
5. Try `AAAAAA`: no sites should be reported.
6. Try `GAATTCGAATTC`: EcoRI should occur at starts 1 and 7.
7. Try `ATGN`: a validation error should appear.
8. Load the example again and download the report.
9. Open How does the code work? and explain the matching loop.

## Short presentation script

“My project is a Simple DNA Restriction-Site Finder. It searches a user-provided DNA sequence for the recognition sites of EcoRI, BamHI and HindIII. I used Python for sequence processing and Streamlit for the interface.

“The program first normalizes and validates the input. It then moves a window along the DNA and compares each segment with the selected enzyme's known recognition sequence. When a match is found, it records the enzyme, start position, end position and top-strand cut boundary.

“The example contains 25 bases and one site for each enzyme. The program supports repeated sites, enzyme selection, no-match messages and downloadable reports. This is an exact sequence finder for linear DNA; finding a recognition site does not guarantee experimental cleavage.”

## Questions your professor may ask

**What is a restriction enzyme?** A protein that recognizes particular DNA sequences and cleaves DNA at defined or related positions. This app supports three enzymes that cut within their recognition sites.

**What is the recognition site for EcoRI?** GAATTC. The top-strand cut is G/AATTC.

**Is the output hardcoded?** The enzyme reference sequences are known data. Match counts and positions are calculated from the user's input.

**Why use a dictionary?** It maps each enzyme name to its site and cleavage pattern in a simple, readable form.

**What does string slicing do?** It takes a part of the DNA string. `sequence[i:i+6]` selects six characters starting at index `i`; the stop index is excluded.

**Why add one to `i`?** Python uses 0-based indexes; biological positions shown in this application are 1-based.

**What happens if there are multiple sites?** The loop records every match rather than stopping after the first.

**Do you search the reverse complement separately?** No. All three included recognition sites are reverse-complement palindromes. Additional nonpalindromic enzymes would require a suitable extension.

**Can this analyze circular plasmid DNA?** Not as circular DNA. It searches a linear input and does not detect sites spanning the end/start junction.

**Does a match guarantee cutting?** No. Methylation, substrate context and experimental conditions affect digestion. The program does not predict reaction efficiency, star activity or fragment sizes.

**What is the difference from a digestion simulator?** This project identifies recognition sites and top-strand cleavage boundaries. It does not simulate digestion fragments or gel electrophoresis.

**What can you add later?** A larger enzyme reference set, circular DNA support, carefully implemented reverse-strand searches and a separate digestion model.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Eight calculation tests cover normalization, invalid/empty input, the example, boundary positions, repeated sites, no matches, enzyme selection and unknown enzymes. Interface tests exercise the example, filtering, invalid input, no-match behavior and clearing.

## Files

```text
RestrictionSiteFinder/
  app.py
  restriction_utils.py
  requirements.txt
  README.md
  tests/
    test_restriction_utils.py
    test_app.py
  .streamlit/
    config.toml
```
#   R e s t r i c t i o n S i t e F i n d e r  
 