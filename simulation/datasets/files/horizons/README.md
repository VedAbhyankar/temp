# JPL Horizons state vectors

Retrieved 2026-10-07 from the Horizons API, https://ssd.jpl.nasa.gov/api/horizons.api (API version 1.2), each file
the whole text it returned. Every query asked for EPHEM_TYPE='VECTORS', VEC_TABLE='2' (position and velocity),
OUT_UNITS='KM-S', REF_PLANE='ECLIPTIC' (ecliptic and mean equinox of J2000), CENTER='500@0' (the Solar System
barycentre), TIME_TYPE='TDB', CSV_FORMAT='YES', OBJ_DATA='YES'.

| Files | COMMAND | START_TIME, STOP_TIME, STEP_SIZE |
|---|---|---|
| b10, b199, b299, b3, b4, b5, b6, b7, b8 `_1682.txt` | 10 (Sun), 199 (Mercury), 299 (Venus), 3 (Earth-Moon barycentre), 4 to 8 (the barycentres of Mars to Neptune) | JD2335640.5, JD2335641.5, 1d |
| halley_1682.txt | 90000026; (1P/Halley, the orbit fitted to the 1682 apparition, "SAO/1682") | JD2335640.5, JD2335641.5, 1d |
| halley_1607_record.txt | 90000025 (1P/Halley, the orbit fitted to the 161 observations of 1607 to 1759, "SAO/1607"), retrieved 2026-10-08 with MAKE_EPHEM='NO': its elements alone, TP 2308304.0406 (1607 Oct 27.54 TDB) | none |
| b10, b5, b6, b7, b8 `_1781_1847.txt` | 10, 5, 6, 7, 8 | 1781-01-01, 1847-01-01, 100d |
| b199, b299, b3, b4 `_1781_1847.txt` | 199, 299, 3, 4 | 1781-01-01, 1781-01-02, 1d |
| b7, b8, b10 `_galle.txt` | 7, 8, 10 | 1846-09-23 11:00, 1846-09-23 11:10, 10m (Galle's moment, 12 h 0 m Berlin mean time) |
| b399 `_galle.txt` | 399 (the Earth's centre) | as the `_galle` files above (retrieved 2026-10-08, for Le Verrier's reduction of Galle's place) |
| b7, b8, b10 `_1847.txt` | 7, 8, 10 | 1847-01-01, 1847-01-02, 1d |
| b10, b5, b6, b7, b8 `_1690_1847.txt` | 10, 5, 6, 7, 8 | 1690-01-01, 1847-01-01, 100d (retrieved 2026-10-07 for the Neptune runs) |
| b199, b299, b3, b4 `_1690_1847.txt` | 199, 299, 3, 4 | 1690-01-01, 1690-01-02, 1d |
| b10, b199, b299, b3, b4, b5, b6, b7, b8 `_1850.txt` | the Sun and the planets | 1850-01-01, 1850-01-02, 1d |

The planets' states are DE441's (the header of each file names its source). `simulation/datasets/horizons.py` reads
them.
| b10, b199, b299, b3, b4, b5, b6, b7, b8 `_halley1705.txt` | the Sun and the planets | JD2335655.31875, JD2335656.31875, 1d (Halley's perihelion of 1682, Sept. 4, 7 h 39 m, Julian, hours from noon: Sept. 14, 19 h 39 m Gregorian; retrieved 2026-10-08) |
| b10, b199, b299, b3, b4, b5, b6, b7, b8 `_1682noon.txt` | the Sun and the planets | JD2335641.0, JD2335642.0, 1d (the SAO/1682 epoch read as 12 h) |

**Observer tables (retrieved 2026-10-08, for `simulation/datasets/galileo_moons.py`).** EPHEM_TYPE OBSERVER,
QUANTITIES 6,20 (the satellite's offset from Jupiter in arcseconds, X toward the east and Y toward the north, its
position angle, and the range), source jup365_merged:

| file | COMMAND, CENTER | START, STOP, STEP |
|---|---|---|
| `galilean_offsets_1610_501.txt` ... `_504.txt` | 501, 502, 503, 504 (Io, Europa, Ganymede, Callisto); 500@399 (geocentric) | 1610-01-07 15:00, 1610-01-18 01:00, 1h |
| `sunset_padua_1610.txt` | 10 (the Sun); coord@399, SITE_COORD 11.8768, 45.4064, 0.012 (Padua), R_T_S_ONLY YES, QUANTITIES 4 | 1610-01-07 15:00, 1610-01-18 01:00, 1m |
