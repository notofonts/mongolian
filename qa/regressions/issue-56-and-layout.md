# Mongolian shaping regression checks

This file records upstream regression cases that must pass before publishing a modified build.

## Issue #56: 3.100+ full / Google Fonts shaping regression

Upstream report: https://github.com/notofonts/mongolian/issues/56

Test the Google Fonts output, not only the hinted or unhinted output. The regression was specific to the full build path that merges the Latin subset.

Use HarfBuzz 14.2.1 or a newer compatible release:

```sh
FONT=fonts/NotoSansMongolian/googlefonts/ttf/NotoSansMongolian-Regular.ttf

hb-shape --language=mn --script=Mong -u 'U+182E,U+1823,U+1829,U+182D,U+1823,U+182F' "$FONT"
hb-shape --language=mn --script=Mong -u 'U+1824,U+182C,U+1820,U+182D,U+1820,U+1837,U+1820,U+182F' "$FONT"
hb-shape --language=mn --script=Mong -u 'U+1835,U+1820,U+182D,U+1824,U+1828' "$FONT"
hb-shape --language=mn --script=Mong -u 'U+1830,U+1824,U+1837,U+182C,U+1824' "$FONT"
hb-shape --language=mn --script=Mong -u 'U+1835,U+1823,U+182C,U+1822,U+1836,U+1820,U+182F' "$FONT"
hb-shape --language=mn --script=Mong -u 'U+1820,U+1830,U+1820,U+182D,U+1824,U+182D,U+1830,U+1820,U+1828' "$FONT"
hb-shape --language=mn --script=Mong -u 'U+1832,U+1820,U+182D,U+1820,U+1828' "$FONT"
hb-shape --language=mn --script=Mong -u 'U+1834,U+1820,U+182E,U+182C,U+1820,U+182D' "$FONT"
hb-shape --language=mn --script=Mong -u 'U+1828,U+1822,U+182D,U+1824,U+1837,U+1833,U+1820,U+182C,U+1824' "$FONT"
```

Expected behavior: compare the selected contextual forms with the known-good v3.002 output recorded in the upstream issue. Words requiring the Hx form must not fall back to the dotted H form, and expected Hudum ligatures must not be replaced by incorrect GO / GA sequences.

## FVS, MVS and nirugu

The upstream GDEF regression also affects marker handling. Test the full and Google Fonts builds with:
- FVS1–FVS4, including valid and ignored selectors;
- MVS and its narrow/wide forms;
- nirugu;
- words where a consonant's gender-sensitive form is selected after a marker.

Compare full / Google Fonts against hinted and unhinted outputs. A build passing only the hinted output is not sufficient.

## Vertical layout and browser alignment

Shaping checks do not establish vertical metrics or browser alignment. Separately inspect:
- presence and values of vhea and vmtx in each distributable TTF;
- vertical writing in Chromium and Firefox;
- horizontal centering in the same fixed-width HTML test cell, comparing Mongolian Baiti and this build;
- glyph ink bounds versus advance width, to distinguish font-side sidebearing from CSS alignment.

Do not change ascender, descender, sidebearings, or CSS to compensate until the source of the offset is measured.
