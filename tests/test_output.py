"""Tests for the output module."""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from output import (
	format_text, format_text_with_chords, format_lilypond,
	format_output, _pitch_to_lilypond, _chord_to_lilypond
)
from pitch import Pitch
from chord import Chord


class TestPitchToLilypond(unittest.TestCase):
	"""Tests for LilyPond pitch conversion."""

	def test_c4(self):
		p = Pitch('C', 4)
		self.assertEqual(_pitch_to_lilypond(p), "c'")

	def test_c5(self):
		p = Pitch('C', 5)
		self.assertEqual(_pitch_to_lilypond(p), "c''")

	def test_c3(self):
		p = Pitch('C', 3)
		self.assertEqual(_pitch_to_lilypond(p), "c")

	def test_c2(self):
		p = Pitch('C', 2)
		self.assertEqual(_pitch_to_lilypond(p), "c,")

	def test_sharp(self):
		p = Pitch('F#', 4)
		self.assertEqual(_pitch_to_lilypond(p), "fis'")

	def test_flat(self):
		p = Pitch('Bb', 4)
		self.assertEqual(_pitch_to_lilypond(p), "bes'")

	def test_b_natural(self):
		"""B natural should not be converted to 'es'."""
		p = Pitch('B', 4)
		self.assertEqual(_pitch_to_lilypond(p), "b'")


class TestChordToLilypond(unittest.TestCase):
	"""Tests for LilyPond chord symbol conversion."""

	def test_major_triad(self):
		c = Chord('C')
		self.assertEqual(_chord_to_lilypond(c), "c")

	def test_minor_triad(self):
		c = Chord('Am')
		self.assertEqual(_chord_to_lilypond(c), "a:m")

	def test_dominant_seventh(self):
		c = Chord('G7')
		self.assertEqual(_chord_to_lilypond(c), "g:7")

	def test_major_seventh(self):
		c = Chord('Cmaj7')
		self.assertEqual(_chord_to_lilypond(c), "c:maj7")

	def test_minor_seventh(self):
		c = Chord('Dm7')
		self.assertEqual(_chord_to_lilypond(c), "d:m7")

	def test_half_diminished(self):
		c = Chord('Bm7b5')
		self.assertEqual(_chord_to_lilypond(c), "b:m7.5-")

	def test_sharp_root(self):
		c = Chord('F#m7')
		self.assertEqual(_chord_to_lilypond(c), "fis:m7")

	def test_flat_root(self):
		c = Chord('Bbmaj7')
		self.assertEqual(_chord_to_lilypond(c), "bes:maj7")


def make_test_melody():
	"""Create a simple test melody result."""
	chord1 = Chord('Dm7')
	chord2 = Chord('G7')
	notes1 = [Pitch('D', 4), Pitch('F', 4), Pitch('A', 4), Pitch('C', 5)]
	notes2 = [Pitch('B', 4), Pitch('D', 5), Pitch('F', 5), Pitch('G', 4)]
	return [(chord1, notes1), (chord2, notes2)]


class TestFormatText(unittest.TestCase):
	"""Tests for text output formatting."""

	def test_basic_format(self):
		melody = make_test_melody()
		output = format_text(melody)
		self.assertIn('D4', output)
		self.assertIn('F4', output)
		self.assertIn('|', output)

	def test_contains_all_notes(self):
		melody = make_test_melody()
		output = format_text(melody)
		self.assertIn('D4', output)
		self.assertIn('F4', output)
		self.assertIn('A4', output)
		self.assertIn('C5', output)
		self.assertIn('B4', output)

	def test_no_trailing_bar(self):
		melody = make_test_melody()
		output = format_text(melody)
		self.assertFalse(output.endswith('|'))


class TestFormatTextWithChords(unittest.TestCase):
	"""Tests for text output with chord symbols."""

	def test_includes_chord_symbols(self):
		melody = make_test_melody()
		output = format_text_with_chords(melody)
		self.assertIn('Dm7', output)
		self.assertIn('G7', output)

	def test_multiline_format(self):
		melody = make_test_melody()
		output = format_text_with_chords(melody)
		lines = output.split('\n')
		self.assertGreater(len(lines), 1)


class TestFormatLilypond(unittest.TestCase):
	"""Tests for LilyPond output formatting."""

	def test_version_header(self):
		melody = make_test_melody()
		output = format_lilypond(melody)
		self.assertIn('\\version', output)

	def test_score_structure(self):
		melody = make_test_melody()
		output = format_lilypond(melody)
		self.assertIn('\\score', output)
		self.assertIn('\\chords', output)
		self.assertIn('\\relative', output)

	def test_chord_symbols_present(self):
		melody = make_test_melody()
		output = format_lilypond(melody)
		self.assertIn('d:m7', output)
		self.assertIn('g:7', output)

	def test_notes_present(self):
		melody = make_test_melody()
		output = format_lilypond(melody)
		# Notes should be in relative format with durations
		self.assertIn("d'", output)  # D4
		self.assertIn("f'", output)  # F4

	def test_title(self):
		melody = make_test_melody()
		output = format_lilypond(melody, title="Test Melody")
		self.assertIn('title = "Test Melody"', output)

	def test_tempo(self):
		melody = make_test_melody()
		output = format_lilypond(melody, tempo=140)
		self.assertIn('\\tempo 4 = 140', output)

	def test_subdivision_eighth(self):
		melody = make_test_melody()
		output = format_lilypond(melody, subdivisions=2)
		self.assertIn('8', output)  # Eighth note duration

	def test_subdivision_quarter(self):
		melody = make_test_melody()
		output = format_lilypond(melody, subdivisions=1)
		self.assertIn('4', output)  # Quarter note duration


class TestFormatOutput(unittest.TestCase):
	"""Tests for the format_output dispatcher."""

	def test_text_format(self):
		melody = make_test_melody()
		output = format_output(melody, output_format='text')
		self.assertIn('D4', output)

	def test_text_chords_format(self):
		melody = make_test_melody()
		output = format_output(melody, output_format='text-chords')
		self.assertIn('Dm7', output)

	def test_lilypond_format(self):
		melody = make_test_melody()
		output = format_output(melody, output_format='lilypond')
		self.assertIn('\\score', output)

	def test_unknown_format_raises(self):
		melody = make_test_melody()
		with self.assertRaises(ValueError):
			format_output(melody, output_format='invalid')


if __name__ == '__main__':
	unittest.main()
