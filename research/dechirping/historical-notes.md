# Historical notes and source register

This is a research lead sheet, not a definitive classified-history narrative. Claims are separated into well-established public literature, system-level context, and details that still need primary-source corroboration.

## 1. Pulse compression: Bell Labs, Dicke, Darlington, and the 1960 paper

Pulse compression addressed the energy-versus-resolution tradeoff of conventional short-pulse radar. A long, coded or swept pulse can carry more energy than a short pulse at the same peak power; a matched filter then concentrates the received energy in delay. Linear-FM (chirp) pulse compression is one important implementation.

The 1960 Bell System Technical Journal paper by John R. Klauder, A. C. Price, Sidney Darlington, and W. J. Albersheim, “The Theory and Design of Chirp Radars,” is a foundational public mathematical treatment. Public patent records associated with Sidney Darlington and Robert H. Dicke are useful primary-source leads:

- [US Patent 2,678,997 — Pulse Transmission](https://patents.google.com/patent/US2678997A/en)
- [US Patent 2,624,876](https://patents.google.com/patent/US2624876A/en)
- [Klauder et al., The Theory and Design of Chirp Radars (1960)](https://archive.org/details/bstj39-4-745)
- [IEEE record for the paper](https://ieeexplore.ieee.org/document/6773600/)

The exact chronology of invention, independent development, classification, and operational deployment should be stated only with support from the patent files, contemporary technical reports, or archival records. “Project Chirp” and claims that a single named project or company owned the entire development path need further verification before being treated as established facts.

Early analog pulse-compression hardware used dispersive delay networks to stretch and recompress pulses. The specific materials and implementations varied; verify any claim about a particular aluminum, quartz, ultrasonic, or later SAW device against a device-specific source.

## 2. Over-the-horizon radar and HF propagation

HF over-the-horizon radar uses ionospheric propagation to extend coverage beyond the geometric horizon. Publicly documented examples include Australia's Jindalee system and the U.S. AN/FPS-118 OTH-B program. Linear-FM waveforms and coherent processing are among the techniques used in radar systems, but waveform details differ by system and era.

Useful source lead:
- [University of Adelaide thesis / research record on OTH radar](https://digital.library.adelaide.edu.au/server/api/core/bitstreams/20fd9d33-969c-49be-beec-6171d27098f5/content)

The FMCW stretch-processing equations in [Mathematical foundations](mathematics.md) describe a generic receiver architecture. Do not infer that every OTHR installation uses the same repeating sawtooth FMCW waveform or processing chain.

## 3. Polyphase waveforms and LPI claims

Frank, P1–P4, and related polyphase sequences are established pulse-compression waveform families. Their matched-filter and ambiguity properties are studied in the radar literature. The presence of a polyphase code does not itself establish that a particular operational platform uses it, nor does it guarantee that an intercept receiver cannot detect the transmission.

Useful background:
- [MathWorks: radar waveform classification](https://www.mathworks.com/help/phased/ug/radar-waveform-classification-using-time-frequency-convolutional-neural-network.html)
- [Polyphase waveform / radar signal literature (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7014522/)
- [IET Signal Processing search record](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/iet-spr.2014.0020)

Specific platform attributions (including claims about AN/APG-77 or named naval systems) require a platform-specific public source. Avoid repeating “enemy receiver sees only thermal noise” as a general property.

## 4. Naval active sonar and HFM

Hyperbolic-FM waveforms have a well-known Doppler tolerance/time-scaling property and are relevant to sonar and other wideband sensing contexts. The ideal mathematical relation is derived in [Mathematical foundations](mathematics.md).

SURTASS LFA and mid-frequency active sonar are publicly documented U.S. Navy capabilities. Behavioral-response research has examined marine mammal responses to naval sonar exposure. Keep the waveform mathematics, system frequency bands, experimental exposure protocols, and ecological findings distinct; do not attribute a particular HFM waveform to a named system without direct documentation.

Source leads:
- [U.S. Navy / NEPA news archive](https://www.nepa.navy.mil/About-NEPA-Website/Media-Resources/News/NewsArticleView/Article/1807387/rocket-science-leads-to-new-whale-discovery/)
- [Yale Environment 360 summary](https://e360.yale.edu/digest/whales_shown_to_flee_from_mid-frequency_military_sonar)
- [Duke Nicholas School summary](https://nicholas.duke.edu/news/military-sonar-can-alter-blue-whale-behavior)

## 5. Ionospheric sounding and HAARP

Ionosondes and chirp sounders use frequency-dependent propagation delay to study ionospheric structure and communications conditions. The group-delay and virtual-height concepts are summarized in [Mathematical foundations](mathematics.md).

HAARP is a research facility for high-frequency interaction with the ionosphere. Claims about a “virtual antenna,” ELF/VLF generation, exact frequency ranges, underwater reach, or operational submarine communications require careful qualification and direct technical sources. Treat such claims as research questions unless the cited experiment establishes the specific mechanism and result.

Useful background leads:
- [NOAA / IOOS HF radar overview](https://ioos.noaa.gov/project/hf-radar/)
- [HAARP official research publications](https://haarp.gi.alaska.edu/)

## 6. Research rule

For each historical claim added later, record: exact claim, source author, title, publisher, publication date, stable URL/identifier, source type (primary/secondary), relevant page or section, and confidence. A source link alone does not establish every adjacent claim in a paragraph.
