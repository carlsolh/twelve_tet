#!/usr/bin/env python3
"""
Command-line interface for the twelve_tet melody generator.

Generates weighted-random melodies over chord progressions using
chord-scale theory principles.

Usage:
    python -m twelve_tet.cli "Dm7 G7 Cmaj7"
    python cli.py "Dm7 G7 Cmaj7" -d 4 --subdivisions 2 --seed 42
    python cli.py "Dm7 G7 Cmaj7" -o lilypond > melody.ly
"""

import argparse
import sys

from melody import generate_melody
from output import format_output
from pitch import Pitch


def parse_args(args=None):
	"""Parse command-line arguments."""
	parser = argparse.ArgumentParser(
		description='Generate melodies over chord progressions',
		formatter_class=argparse.RawDescriptionHelpFormatter,
		epilog='''
Examples:
  %(prog)s "Dm7 G7 Cmaj7"
  %(prog)s "Am7 D7 Gmaj7" -d 2 --subdivisions 4
  %(prog)s "Fm7 Bb7 Ebmaj7" -o lilypond --title "Blues in Eb"
  %(prog)s "Cm7" --seed 42
'''
	)

	parser.add_argument(
		'progression',
		help='Chord progression (space-separated chord symbols)'
	)

	parser.add_argument(
		'-d', '--duration',
		type=int,
		default=4,
		metavar='BEATS',
		help='Beats per chord (default: 4)'
	)

	parser.add_argument(
		'-s', '--subdivisions',
		type=int,
		default=2,
		metavar='N',
		help='Notes per beat: 1=quarter, 2=eighth, 4=sixteenth (default: 2)'
	)

	parser.add_argument(
		'--seed',
		type=int,
		default=None,
		metavar='N',
		help='Random seed for reproducibility'
	)

	parser.add_argument(
		'-o', '--output',
		choices=['text', 'text-chords', 'lilypond'],
		default='text',
		help='Output format (default: text)'
	)

	parser.add_argument(
		'--low',
		default='E3',
		metavar='NOTE',
		help='Lowest pitch, e.g., E3 (default: E3)'
	)

	parser.add_argument(
		'--high',
		default='E5',
		metavar='NOTE',
		help='Highest pitch, e.g., E5 (default: E5)'
	)

	parser.add_argument(
		'--title',
		default=None,
		help='Title for LilyPond output'
	)

	parser.add_argument(
		'--tempo',
		type=int,
		default=120,
		metavar='BPM',
		help='Tempo for LilyPond output (default: 120)'
	)

	return parser.parse_args(args)


def parse_pitch(pitch_str):
	"""
	Parse a pitch string like 'E3' or 'F#4' into a Pitch object.

	Args:
		pitch_str: String like 'C4', 'F#3', 'Bb5'

	Returns:
		Pitch object
	"""
	# Split into note name and octave
	# Note name can be 1-2 chars (C, C#, Bb)
	# Octave is the remaining digits
	i = 1
	while i < len(pitch_str) and not pitch_str[i].isdigit():
		i += 1

	if i >= len(pitch_str):
		raise ValueError(f"Invalid pitch: {pitch_str} (missing octave)")

	name = pitch_str[:i]
	octave = int(pitch_str[i:])

	return Pitch(name, octave)


def main(args=None):
	"""Main entry point."""
	opts = parse_args(args)

	try:
		low = parse_pitch(opts.low)
		high = parse_pitch(opts.high)
	except ValueError as e:
		print(f"Error: {e}", file=sys.stderr)
		return 1

	try:
		melody = generate_melody(
			opts.progression,
			beats_per_chord=opts.duration,
			subdivisions=opts.subdivisions,
			seed=opts.seed,
			low=low,
			high=high
		)
	except ValueError as e:
		print(f"Error parsing chord progression: {e}", file=sys.stderr)
		return 1

	output = format_output(
		melody,
		output_format=opts.output,
		beats_per_chord=opts.duration,
		subdivisions=opts.subdivisions,
		title=opts.title,
		tempo=opts.tempo
	)

	print(output)
	return 0


if __name__ == '__main__':
	sys.exit(main())
