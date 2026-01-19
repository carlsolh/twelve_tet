# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Python library for working with Twelve-Tone Equal Temperament (12-TET), the standard Western musical tuning system that divides an octave into 12 equally-spaced semitone intervals.

## Architecture

Single module (`twelve_tet.py`) with two classes:

- **PitchClass** - Stub class, not yet implemented
- **Twelve_TET** - Main class that generates pitch frequencies and scales

Key data structures:
- `pitches` - List of 132 frequencies calculated from reference pitch (default A=440Hz) using equal temperament formula: `ref * 2^(n/12)`
- `classes` - Dictionary mapping note names to frequency lists across 11 octaves. Includes enharmonic equivalents (e.g., `fs`/`gf`, `gs`/`af`)
- `modes` - Seven diatonic modes defined as semitone step patterns (ionian, dorian, phrygian, lydian, mixolydian, aeolian, locrian)

The octave arrangement starts on E (not C), with A at index 5 within each octave. Reference pitch 440Hz is at index 53 in the pitches array.

## Usage

```python
from twelve_tet import Twelve_TET

tet = Twelve_TET(ref=440.0)
c_major = tet.scale(key=0, mode=tet.modes['ionian'])
a_frequencies = tet.classes['a']  # A notes across all octaves
```

## Development Notes

- Pure Python, no dependencies
- Uses tabs for indentation
- No build system or tests currently exist
