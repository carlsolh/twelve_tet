"""Tests for the chord module."""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chord import Chord, parse_progression


class TestChordParsing(unittest.TestCase):
	"""Tests for chord symbol parsing."""

	def test_parse_major_triad(self):
		c = Chord('C')
		self.assertEqual(c.root_name, 'C')
		self.assertEqual(c.root_pc, 0)
		self.assertEqual(c.quality, '')

	def test_parse_minor_triad(self):
		c = Chord('Am')
		self.assertEqual(c.root_name, 'A')
		self.assertEqual(c.root_pc, 9)
		self.assertEqual(c.quality, 'm')

	def test_parse_dominant_seventh(self):
		c = Chord('G7')
		self.assertEqual(c.root_name, 'G')
		self.assertEqual(c.root_pc, 7)
		self.assertEqual(c.quality, '7')

	def test_parse_major_seventh(self):
		c = Chord('Cmaj7')
		self.assertEqual(c.root_name, 'C')
		self.assertEqual(c.quality, 'maj7')

	def test_parse_minor_seventh(self):
		c = Chord('Dm7')
		self.assertEqual(c.root_name, 'D')
		self.assertEqual(c.root_pc, 2)
		self.assertEqual(c.quality, 'm7')

	def test_parse_half_diminished(self):
		c = Chord('Bm7b5')
		self.assertEqual(c.root_name, 'B')
		self.assertEqual(c.quality, 'm7b5')

	def test_parse_diminished_seventh(self):
		c = Chord('Cdim7')
		self.assertEqual(c.root_name, 'C')
		self.assertEqual(c.quality, 'dim7')

	def test_parse_sharp_root(self):
		c = Chord('F#m7')
		self.assertEqual(c.root_name, 'F#')
		self.assertEqual(c.root_pc, 6)

	def test_parse_flat_root(self):
		c = Chord('Bbmaj7')
		self.assertEqual(c.root_name, 'Bb')
		self.assertEqual(c.root_pc, 10)

	def test_parse_lowercase_root(self):
		c = Chord('dm7')
		self.assertEqual(c.root_name, 'D')
		self.assertEqual(c.quality, 'm7')

	def test_invalid_chord_raises(self):
		with self.assertRaises(ValueError):
			Chord('Xmaj7')

	def test_unknown_quality_raises(self):
		with self.assertRaises(ValueError):
			Chord('Csus4')  # Not in MVP


class TestChordTones(unittest.TestCase):
	"""Tests for chord tone retrieval."""

	def test_major_triad_intervals(self):
		c = Chord('C')
		self.assertEqual(c.chord_tones, [0, 4, 7])

	def test_minor_triad_intervals(self):
		c = Chord('Am')
		self.assertEqual(c.chord_tones, [0, 3, 7])

	def test_dominant_seventh_intervals(self):
		c = Chord('G7')
		self.assertEqual(c.chord_tones, [0, 4, 7, 10])

	def test_major_seventh_intervals(self):
		c = Chord('Cmaj7')
		self.assertEqual(c.chord_tones, [0, 4, 7, 11])

	def test_minor_seventh_intervals(self):
		c = Chord('Dm7')
		self.assertEqual(c.chord_tones, [0, 3, 7, 10])

	def test_half_diminished_intervals(self):
		c = Chord('Bm7b5')
		self.assertEqual(c.chord_tones, [0, 3, 6, 10])

	def test_diminished_seventh_intervals(self):
		c = Chord('Cdim7')
		self.assertEqual(c.chord_tones, [0, 3, 6, 9])

	def test_chord_tone_pitch_classes_c(self):
		c = Chord('Cmaj7')
		# C=0, E=4, G=7, B=11
		self.assertEqual(c.chord_tone_pcs, [0, 4, 7, 11])

	def test_chord_tone_pitch_classes_d(self):
		c = Chord('Dm7')
		# D=2, F=5, A=9, C=0
		self.assertEqual(c.chord_tone_pcs, [2, 5, 9, 0])

	def test_chord_tone_pitch_classes_g(self):
		c = Chord('G7')
		# G=7, B=11, D=2, F=5
		self.assertEqual(c.chord_tone_pcs, [7, 11, 2, 5])


class TestChordScales(unittest.TestCase):
	"""Tests for chord-scale theory mappings."""

	def test_major_uses_ionian(self):
		c = Chord('C')
		self.assertEqual(c.scale_name, 'ionian')

	def test_major7_uses_ionian(self):
		c = Chord('Cmaj7')
		self.assertEqual(c.scale_name, 'ionian')

	def test_minor_uses_dorian(self):
		c = Chord('Dm')
		self.assertEqual(c.scale_name, 'dorian')

	def test_minor7_uses_dorian(self):
		c = Chord('Dm7')
		self.assertEqual(c.scale_name, 'dorian')

	def test_dominant7_uses_mixolydian(self):
		c = Chord('G7')
		self.assertEqual(c.scale_name, 'mixolydian')

	def test_half_dim_uses_locrian(self):
		c = Chord('Bm7b5')
		self.assertEqual(c.scale_name, 'locrian')

	def test_scale_pitch_classes_c_ionian(self):
		c = Chord('C')
		# C D E F G A B = 0 2 4 5 7 9 11
		self.assertEqual(c.scale_pcs, [0, 2, 4, 5, 7, 9, 11])

	def test_scale_pitch_classes_d_dorian(self):
		c = Chord('Dm7')
		# D E F G A B C = 2 4 5 7 9 11 0
		self.assertEqual(c.scale_pcs, [2, 4, 5, 7, 9, 11, 0])


class TestPitchCategorization(unittest.TestCase):
	"""Tests for pitch categorization."""

	def test_is_chord_tone(self):
		c = Chord('Cmaj7')
		self.assertTrue(c.is_chord_tone(0))   # C
		self.assertTrue(c.is_chord_tone(4))   # E
		self.assertTrue(c.is_chord_tone(7))   # G
		self.assertTrue(c.is_chord_tone(11))  # B
		self.assertFalse(c.is_chord_tone(2))  # D

	def test_is_scale_tone(self):
		c = Chord('Cmaj7')
		self.assertTrue(c.is_scale_tone(0))   # C
		self.assertTrue(c.is_scale_tone(2))   # D
		self.assertTrue(c.is_scale_tone(4))   # E
		self.assertFalse(c.is_scale_tone(1))  # C#

	def test_is_avoid_note_f_over_cmaj7(self):
		"""F is an avoid note over Cmaj7 (half-step above E)."""
		c = Chord('Cmaj7')
		self.assertTrue(c.is_avoid_note(5))  # F

	def test_chord_tones_are_not_avoid(self):
		c = Chord('Cmaj7')
		for pc in c.chord_tone_pcs:
			self.assertFalse(c.is_avoid_note(pc))

	def test_categorize_pitch_chord(self):
		c = Chord('G7')
		self.assertEqual(c.categorize_pitch(7), 'chord')   # G
		self.assertEqual(c.categorize_pitch(11), 'chord')  # B

	def test_categorize_pitch_scale(self):
		c = Chord('G7')
		self.assertEqual(c.categorize_pitch(9), 'scale')  # A

	def test_categorize_pitch_chromatic(self):
		c = Chord('C')
		self.assertEqual(c.categorize_pitch(1), 'chromatic')  # C#


class TestProgression(unittest.TestCase):
	"""Tests for progression parsing."""

	def test_parse_ii_v_i(self):
		prog = parse_progression('Dm7 G7 Cmaj7')
		self.assertEqual(len(prog), 3)
		self.assertEqual(prog[0].symbol, 'Dm7')
		self.assertEqual(prog[1].symbol, 'G7')
		self.assertEqual(prog[2].symbol, 'Cmaj7')

	def test_parse_single_chord(self):
		prog = parse_progression('Am7')
		self.assertEqual(len(prog), 1)
		self.assertEqual(prog[0].quality, 'm7')

	def test_parse_with_accidentals(self):
		prog = parse_progression('F#m7 B7 Emaj7')
		self.assertEqual(prog[0].root_pc, 6)  # F#
		self.assertEqual(prog[1].root_pc, 11)  # B
		self.assertEqual(prog[2].root_pc, 4)  # E


class TestChordRootPitch(unittest.TestCase):
	"""Tests for root pitch generation."""

	def test_root_pitch_default_octave(self):
		c = Chord('Dm7')
		p = c.root_pitch()
		self.assertEqual(str(p), 'D4')

	def test_root_pitch_custom_octave(self):
		c = Chord('G7')
		p = c.root_pitch(3)
		self.assertEqual(str(p), 'G3')


class TestStringRepresentation(unittest.TestCase):
	"""Tests for string representations."""

	def test_str(self):
		c = Chord('Dm7')
		self.assertEqual(str(c), 'Dm7')

	def test_repr(self):
		c = Chord('G7')
		self.assertEqual(repr(c), "Chord('G7')")


if __name__ == '__main__':
	unittest.main()
