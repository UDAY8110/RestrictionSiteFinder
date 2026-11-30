"""Interface only; the simple search algorithm is in restriction_utils.py."""
import streamlit as st
from restriction_utils import ENZYMES, EXAMPLE, clean_sequence, find_sites

st.set_page_config(page_title="Restriction Studio | DNA Site Finder", page_icon="✂️", layout="wide")
st.markdown("""<style>
.stApp{background:#f5f3ed;color:#242724;}
[data-testid="stHeader"]{background:#f5f3ede8;}
.block-container{max-width:1260px;padding-top:4.5rem;padding-bottom:3rem;}
h1,h2,h3{color:#242724;letter-spacing:-.045em;}
h1{font-weight:800!important;}p,li{line-height:1.65;}
.masthead{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #d9d8ce;padding-bottom:16px;margin-bottom:28px;font-size:14px;letter-spacing:.05em;}
.brand{font-weight:800;font-size:19px;letter-spacing:-.04em;}.brand b{color:#b63e16;}
.stamp{font-family:monospace;color:#666b60;font-size:12px;}
.hero{background:#252c26;color:#fcfaf3;padding:32px 36px;border-radius:5px;margin-bottom:28px;}
.hero .tag{color:#ffb18b;font-size:12px;letter-spacing:.16em;font-weight:700;}
.hero h1{color:#fcfaf3;font-size:clamp(2.5rem,5vw,4.4rem);line-height:1.05;margin:14px 0;}
.hero p{color:#cdd4c7;max-width:620px;font-size:16px;margin:0;}
.hero .accent{color:#ff9b65;}
.steps{display:flex;gap:20px;flex-wrap:wrap;margin-top:22px;color:#d4dacd;font-size:12px;letter-spacing:.05em;}
.steps span{border-top:1px solid #5f6b59;padding-top:9px;}
.section-label{font-size:12px;color:#9e3b18;letter-spacing:.13em;font-weight:700;margin-bottom:7px;}
.reference-card{background:#eeece3;border:1px solid #d9d8cb;border-left:4px solid #bd481f;padding:15px 18px;margin:10px 0 13px;border-radius:4px;}
.reference-card strong{font-size:18px;}.reference-card code{display:block;font-size:19px;background:transparent;padding:4px 0;letter-spacing:.14em;}
.reference-card small{color:#646b60;}
[data-testid="stTextArea"] textarea{font-family:Consolas,monospace;font-size:18px!important;line-height:1.7;letter-spacing:.06em;background:#fffef9;}
[data-testid="stBaseButton-primary"]{background:#bf461f;border-color:#bf461f;color:white;min-height:48px;font-weight:700;}
[data-testid="stBaseButton-secondary"]{background:#fcfbf6;border:1px solid #c7cabc;color:#303a2d;}
[data-testid="stMetric"]{background:#e9eddf;border:1px solid #d2d9c4;border-radius:5px;padding:18px 22px;}
[data-testid="stMetricValue"]{color:#334c2d;font-weight:750;}
.ready{border:1px dashed #b9c0ad;text-align:center;padding:28px 20px;background:#eff0e7;border-radius:5px;margin:22px 0;}
.ready h3{font-size:20px;margin:8px 0;}.ready p{color:#676f5d;margin:0;font-size:14px;}
.footer-note{border-top:1px solid #d8d9ce;padding-top:18px;margin-top:28px;color:#68705f;font-size:13px;}
@media(max-width:700px){.hero{padding:24px}.hero h1{font-size:2.6rem}.stamp{display:none}.block-container{padding:4.5rem 1.3rem 1.3rem}.masthead{margin-bottom:18px}}
</style>""", unsafe_allow_html=True)

COLORS = {"EcoRI": "#b8441d", "BamHI": "#486c40", "HindIII": "#695c93"}


def set_sequence(value):
    st.session_state.dna_input = value


def draw_site_map(sequence, matches):
    """Use calculated coordinates to draw recognition intervals and cut boundaries."""
    length = len(sequence)
    svg = ['<svg viewBox="0 0 900 235" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Linear DNA recognition-site map">', '<rect width="900" height="235" fill="#fffef9" rx="6"/>']
    for row, enzyme in enumerate(ENZYMES):
        y = 42 + row * 57
        svg.append(f'<text x="20" y="{y+5}" font-size="15" font-family="sans-serif" fill="{COLORS[enzyme]}">{enzyme}</text><line x1="125" y1="{y}" x2="855" y2="{y}" stroke="#d4d8c9" stroke-width="3"/>')
    for match in matches[:30]:
        y = 42 + list(ENZYMES).index(match['Enzyme']) * 57
        start = 125 + (match['Start (1-based)'] - 1) / length * 730
        end = 125 + match['End (inclusive)'] / length * 730
        cut = 125 + match['Top-strand cut after base'] / length * 730
        color = COLORS[match['Enzyme']]
        svg.append(f'<g><title>{match["Enzyme"]}: site {match["Start (1-based)"]}-{match["End (inclusive)"]}; cut after {match["Top-strand cut after base"]}</title><rect x="{start}" y="{y-8}" width="{max(end-start,2)}" height="16" fill="{color}" opacity=".25"/><line x1="{cut}" x2="{cut}" y1="{y-13}" y2="{y+13}" stroke="{color}" stroke-width="2"/></g>')
    svg.append(f'<text x="125" y="213" font-family="sans-serif" font-size="13" fill="#626b57">5′ · start</text><text x="855" y="213" text-anchor="end" font-family="sans-serif" font-size="13" fill="#626b57">{length} nt · 3′</text></svg>')
    st.image(''.join(svg), width='stretch')
    st.caption("Shaded blocks = recognition sequences. Vertical ticks = top-strand cut boundaries. Exact coordinates are in the table below. This is a linear site map, not a digestion simulation.")
    if len(matches) > 30:
        st.caption("Map shows the first 30 sites; the table and report include every match.")


st.markdown('<div class="masthead"><span class="brand">RESTRICTION<b> / </b>STUDIO</span><span class="stamp">DNA TOOLS · RECOMBINANT DNA TECHNOLOGY</span></div><div class="hero"><div class="tag">A SMALL TOOL FOR MOLECULAR DISCOVERY</div><h1>Every cut starts<br>with a <span class="accent">sequence.</span></h1><p>Locate restriction-enzyme recognition sites. See where they occur. Understand the sequence behind every result.</p><div class="steps"><span>01 / ENTER DNA</span><span>02 / CHOOSE ENZYMES</span><span>03 / EXPLORE SITES</span></div></div>', unsafe_allow_html=True)

main, reference = st.columns([2.15, 1], gap="large")
with reference:
    st.markdown('<div class="section-label">THE ENZYME SHELF</div>', unsafe_allow_html=True)
    st.subheader("Know your cutters.")
    for enzyme, pattern in ENZYMES.items():
        st.markdown(f'<div class="reference-card" style="border-left-color:{COLORS[enzyme]}"><strong>{enzyme}</strong><code style="color:{COLORS[enzyme]}">{pattern}</code><small>6-base recognition sequence · sticky ends</small></div>', unsafe_allow_html=True)
    st.caption("The slash marks the cut boundary on the supplied 5′ to 3′ strand.")
    st.markdown("[Enzyme reference: NEB](https://www.neb.com/en/tools-and-resources/usage-guidelines/restriction-enzymes-for-droplet-digital-pcr)")

with main:
    st.markdown('<div class="section-label">YOUR SEQUENCE WORKBENCH</div>', unsafe_allow_html=True)
    st.subheader("Start with your DNA.")
    st.text_area("DNA sequence (5′ to 3′)", key="dna_input", height=150, placeholder=EXAMPLE)
    st.caption("Sequence only. Uppercase or lowercase is fine; spaces and line breaks are removed.")
    left, right = st.columns(2)
    left.button("Load Example", on_click=set_sequence, args=(EXAMPLE,), width="stretch")
    right.button("Clear", on_click=set_sequence, args=("",), width="stretch")
    selected = st.multiselect("Select enzymes", options=list(ENZYMES), default=list(ENZYMES))
    search = st.button("Find Restriction Sites", type="primary", width="stretch")

if search:
    if not selected:
        st.warning("Select at least one enzyme.")
    else:
        try:
            sequence = clean_sequence(st.session_state.dna_input)
            matches = find_sites(sequence, selected)
        except ValueError as error:
            st.error(str(error))
        else:
            st.divider()
            st.markdown('<div class="section-label">THE RESULTS ARE IN</div>', unsafe_allow_html=True)
            st.subheader("Your sequence, mapped.")
            one, two = st.columns(2)
            one.metric("Sequence length", f"{len(sequence)} nt")
            two.metric("Recognition sites found", len(matches))
            st.markdown("#### Recognition-site map")
            draw_site_map(sequence, matches)
            summary = [{"Enzyme": enzyme, "Site count": sum(row["Enzyme"] == enzyme for row in matches)} for enzyme in selected]
            st.subheader("Sites per enzyme")
            st.dataframe(summary, hide_index=True, width="stretch")
            lines = ["RestrictionSite Finder report", "Sequence (5' to 3'): " + sequence, "Length: " + str(len(sequence)) + " nt", "Selected enzymes: " + ", ".join(selected), "Total sites: " + str(len(matches))]
            if matches:
                st.subheader("Match positions")
                st.dataframe(matches, hide_index=True, width="stretch")
                for row in matches:
                    lines.append(f"{row['Enzyme']}: {row['Recognition site']}, start {row['Start (1-based)']}, end {row['End (inclusive)']}, top-strand cut after base {row['Top-strand cut after base']}")
            else:
                st.info("No recognition sites found for the selected enzymes.")
                lines.append("No recognition sites found.")
            st.caption("Positions are 1-based and inclusive. A cut after base 4 is the boundary between bases 4 and 5.")
            note = "Exact sequence matching only. Linear DNA; three supported enzymes. No prediction of actual digestion, methylation effects, star activity or reaction efficiency."
            st.download_button("Download TXT report", data="\n".join(lines + [note]), file_name="restriction_sites.txt", mime="text/plain", on_click="ignore")
elif not st.session_state.get("dna_input"):
    st.markdown('<div class="ready"><h3>A sequence is all you need.</h3><p>Load our example to discover three enzyme sites, or paste your own DNA above.</p></div>', unsafe_allow_html=True)

with st.expander("How does the code work?"):
    st.write("1. Remove whitespace and convert to uppercase.\n2. Reject anything except A, T, G and C.\n3. Select each enzyme's known recognition sequence.\n4. Compare a window of the same length at every DNA position.\n5. Save matches and convert Python's 0-based index to a 1-based position.")
    st.code('for i in range(len(sequence) - len(site) + 1):\n    if sequence[i:i + len(site)] == site:\n        start_position = i + 1', language="python")
    st.write("All supported sites are reverse-complement palindromes, so a separate reverse-strand scan is unnecessary for these three enzymes. The map shows the same calculated results visually.")
st.markdown('<div class="footer-note">MINI PROJECT 05 / SIMPLE DNA RESTRICTION-SITE FINDER<br>Recognition-site prediction only. Experimental cleavage depends on additional conditions. Linear DNA only; sites across a circular end/start junction are not detected.</div>', unsafe_allow_html=True)

