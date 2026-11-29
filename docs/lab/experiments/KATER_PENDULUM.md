# Kater's reversible pendulum (Tier 9, Stop 5)

Status: read in part (the description, the sets of results and the final lines read; the discussion of the sources of
error read as headings only).

Source read: H. Kater, "An Account of Experiments for determining the Length of the Pendulum vibrating Seconds in the
Latitude of London", *Philosophical Transactions of the Royal Society of London* 108, 33 to 102 (1818) (volume and pages as
in `docs/project/sources/TO_READ.md` D9.7; Crossref returned another paper for the DOI I tried, so the volume and the
pages stay "to confirm" here). Full text, JSTOR Early Journal Content, at https://archive.org/details/jstor-107460
(OCR text read 2026-11-29).

## What it measured

The length of the seconds pendulum, the length of a simple pendulum that swings once a second, at a house in Portland
Place, London, by the reversible pendulum: a bar with two knife edges whose distance is the length when the periods
about the two edges agree.

## The apparatus

- A bar of plate brass 1.5 inches wide and one eighth of an inch thick, two triangular holes for the knife edges 39.4
  inches apart, four hammered brass knees 6 inches long and three quarters of an inch thick screwed to the ends, with a
  movable weight (the description of the pendulum, page to confirm).
- The rate read against a clock by coincidences of the pendulum with Hardy's clock; the number of vibrations in 24 hours
  deduced from each interval (page to confirm).
- The knife edges' distance measured against the scale of Sir George Shuckburgh Evelyn and against General Roy's scale
  and Bird's Parliamentary standard.

## The numbers, with locators

- Twelve sets of experiments; the mean of the twelve, before the corrections, is 39.13829 inches (the results table
  before page 88).
- Corrected to the level of the sea (83 feet; radius of the Earth 3954.583 miles for the latitude, page 88): 39.1386
  inches.
- The greatest difference between the mean and any one of the twelve sets is 0.00028 inch; seven of the twelve are
  within one ten-thousandth of an inch of the mean (page 88).
- The final statement (page 93): the length in vacuo at sea level, at 62 F (the OCR prints a damaged "52 or 62"; to
  confirm on the scan), by Shuckburgh's standard 39.13860 inches; by Roy's scale 39.13717; by Bird's Parliamentary
  standard 39.1384 (last digit damaged in the OCR). The latitude is 51 degrees 31 minutes 8.4 seconds north (OCR).
- The author notes that every experiment is retained, one set excepted because the clock's rate on the day was taken from
  the next day (page 93).

## A point for the owner's list

`TO_READ.md` D9.7 and D9.8 gave 39.13929 and 39.13858 inches. Neither value is in this paper's text (searched for
39,139 and 39.139). Where they came from, by a second sprint's check: 39.13858 is quoted "from knife edge to knife edge" at
62 degrees Fahrenheit, in a vacuum, at sea level, "Kater, 1818" in the arXiv paper 2211.11441 (2022), page 3, text read;
it differs from the paper's own 39.13860 by 0.00002 inch and carries no page of the original, so it is a secondary
rounding or misreading of the 1818 value. For 39.13929 no source was found: the Tier 9 register (`docs/project/plans/archive/tier9.md`,
D9.7) records it as taken "from two search summaries", a web search for the figure in this sprint returned nothing, and it
exceeds the paper's value by 0.00069 inch. The row of `TO_READ.md` now gives the paper's figures and marks both
earlier ones unsourced; the dataset `simulation/datasets/seconds_pendulum.py` already uses the paper's value.

## What the preset needs

The pendulum at the recorded sizes; the two periods tuned to agree; the length found as the knife-edge distance; the
three standards as three conversions of the same length, so the dispersion among them (about 0.0014 inch) is shown as a
systematic offset between the scales and no scatter.

## Left unread

The sections on the sources of error (the knife-edge distance, the vibrations in 24 hours, temperature, the air) were
read as headings and the temperature correction's constants; read them before the preset's σ is set.
