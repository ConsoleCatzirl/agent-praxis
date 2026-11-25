# Factory Lifecycle

Medium confidence belongs to both Unstable and Stable, with hysteresis: the stage changes only when confidence crosses out of Medium. A move from Medium to High makes an Unstable product Stable; a move from Medium to Low makes a Stable product Unstable. A move from Low to Medium keeps a product Unstable, and a move from High to Medium keeps it Stable. A major (breaking) revision of a product lowers its confidence (a Stable product at High goes to Medium) and leaves its stage alone; a minor (feature) or patch (fix) revision changes neither.

## Stages

- Unstable
- Stable
- Retired

## Stage Flow

State-machine grammar for this lifecycle:

```
New -> Unstable
Unstable -> [ Stable | Retired | Cleared ]
Stable -> [ Unstable | Retired ]
Retired -> [ Unstable | Cleared ]
```

## Stage 1: Unstable

**Confidence:** [ Low | Medium ]

**Entry Paths:**
Low: [ New | Stable | Retired ]
Medium: [ New | Retired ]

**Exit Paths:**
Unstable: [ Low | Medium ]
Stable: High
Retired: [ None | Low | Medium ]
Cleared: None

## Stage 2: Stable

**Confidence:** [ Medium | High | Complete ]

**Entry Paths:**
Medium: Stable
High: [ Unstable | Stable ]
Complete: Stable

**Exit Paths:**
Stable: [ Medium | High | Complete ]
Retired: [ Medium | High | Complete ]
Unstable: [ Low ]

## Stage 3: Retired

A fall of confidence from Low to None is a retirement: the product moves from Unstable to Retired at None in the same move, and an installed product is uninstalled with it.

**Confidence:** [ Any ]

**Entry Paths:**
None: Unstable
Low: Unstable
Medium: [ Unstable | Stable ]
High: Stable
Complete: Stable

**Exit Paths:**
Unstable: [ None | Low | Medium ]
Cleared: [ Any ]

