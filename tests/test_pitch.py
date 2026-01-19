"""Tests for the pitch module."""

import unittest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pitch import Pitch, pitches_in_range, NAME_TO_PC


class TestPitchCreation(unittest.TestCase):
	"""Tests for Pitch construction and basic properties."""

	def test_create_c4(self):
		p = Pitch('C', 4)
		self.assertEqual(p.name, 'C')
		self.assertEqual(p.octave, 4)
		self.assertEqual(p.pitch_class, 0)

	def test_create_a4(self):
		p = Pitch('A', 4)
		self.assertEqual(p.name, 'A')
		self.assertEqual(p.octave, 4)
		self.assertEqual(p.pitch_class, 9)

	def test_create_with_sharp(self):
		p = Pitch('F#', 3)
		self.assertEqual(p.name, 'F#')
		self.assertEqual(p.octave, 3)
		self.assertEqual(p.pitch_class, 6)

	def test_create_with_flat(self):
		p = Pitch('Bb', 2)
		self.assertEqual(p.name, 'Bb')
		self.assertEqual(p.octave, 2)
		self.assertEqual(p.pitch_class, 10)

	def test_create_lowercase(self):
		p = Pitch('c', 4)
		self.assertEqual(p.pitch_class, 0)

	def test_invalid_note_name(self):
		with self.assertRaises(ValueError):
			Pitch('X', 4)

	def test_enharmonic_equivalence(self):
		"""F# and Gb should have the same pitch class."""
		fs = Pitch('F#', 4)
		gf = Pitch('Gb', 4)
		self.assertEqual(fs.pitch_class, gf.pitch_class)
		self.assertEqual(fs, gf)


class TestPitchClassCreation(unittest.TestCase):
	"""Tests for creating Pitch from pitch class."""

	def test_from_pitch_class_c(self):
		p = Pitch.from_pitch_class(0, 4)
		self.assertEqual(p.name, 'C')
		self.assertEqual(p.octave, 4)

	def test_from_pitch_class_sharp(self):
		p = Pitch.from_pitch_class(6, 4, prefer_sharp=True)
		self.assertEqual(p.name, 'F#')

	def test_from_pitch_class_flat(self):
		p = Pitch.from_pitch_class(6, 4, prefer_sharp=False)
		self.assertEqual(p.name, 'Gb')


class TestMidiConversion(unittest.TestCase):
	"""Tests for MIDI number conversion."""

	def test_c4_is_midi_60(self):
		p = Pitch('C', 4)
		self.assertEqual(p.to_midi(), 60)

	def test_a4_is_midi_69(self):
		p = Pitch('A', 4)
		self.assertEqual(p.to_midi(), 69)

	def test_c0_is_midi_12(self):
		p = Pitch('C', 0)
		self.assertEqual(p.to_midi(), 12)

	def test_from_midi_60(self):
		p = Pitch.from_midi(60)
		self.assertEqual(p.name, 'C')
		self.assertEqual(p.octave, 4)

	def test_from_midi_69(self):
		p = Pitch.from_midi(69)
		self.assertEqual(p.name, 'A')
		self.assertEqual(p.octave, 4)

	def test_midi_roundtrip(self):
		"""Converting to MIDI and back should preserve the pitch."""
		for midi in range(21, 108):  # Piano range
			p = Pitch.from_midi(midi)
			self.assertEqual(p.to_midi(), midi)


class TestFrequency(unittest.TestCase):
	"""Tests for frequency calculation."""

	def test_a4_is_440(self):
		p = Pitch('A', 4)
		self.assertAlmostEqual(p.frequency(), 440.0, places=3)

	def test_a5_is_880(self):
		p = Pitch('A', 5)
		self.assertAlmostEqual(p.frequency(), 880.0, places=3)

	def test_a3_is_220(self):
		p = Pitch('A', 3)
		self.assertAlmostEqual(p.frequency(), 220.0, places=3)

	def test_custom_reference(self):
		p = Pitch('A', 4)
		self.assertAlmostEqual(p.frequency(ref=442.0), 442.0, places=3)


class TestTetIndex(unittest.TestCase):
	"""Tests for Twelve_TET index calculation."""

	def test_a4_index_is_53(self):
		"""A4 (440Hz) should be at index 53 in Twelve_TET.pitches."""
		p = Pitch('A', 4)
		self.assertEqual(p.tet_index(), 53)

	def test_e_at_octave_start(self):
		"""E should be at offset 0 within its TET octave."""
		p = Pitch('E', 4)
		idx = p.tet_index()
		self.assertEqual(idx % 12, 0)

	def test_c_at_offset_8(self):
		"""C should be at offset 8 within its TET octave."""
		p = Pitch('C', 4)
		idx = p.tet_index()
		self.assertEqual(idx % 12, 8)

	def test_tet_index_ordering(self):
		"""Indices should increase with pitch."""
		pitches = [Pitch('C', 4), Pitch('D', 4), Pitch('E', 4), Pitch('A', 4)]
		indices = [p.tet_index() for p in pitches]
		self.assertEqual(indices, sorted(indices))


class TestIntervals(unittest.TestCase):
	"""Tests for interval calculation."""

	def test_unison(self):
		p1 = Pitch('C', 4)
		p2 = Pitch('C', 4)
		self.assertEqual(p1.interval_to(p2), 0)

	def test_octave(self):
		p1 = Pitch('C', 4)
		p2 = Pitch('C', 5)
		self.assertEqual(p1.interval_to(p2), 12)

	def test_fifth(self):
		p1 = Pitch('C', 4)
		p2 = Pitch('G', 4)
		self.assertEqual(p1.interval_to(p2), 7)

	def test_descending(self):
		p1 = Pitch('G', 4)
		p2 = Pitch('C', 4)
		self.assertEqual(p1.interval_to(p2), -7)


class TestTranspose(unittest.TestCase):
	"""Tests for transposition."""

	def test_transpose_up_octave(self):
		p = Pitch('C', 4)
		p2 = p.transpose(12)
		self.assertEqual(p2.name, 'C')
		self.assertEqual(p2.octave, 5)

	def test_transpose_up_fifth(self):
		p = Pitch('C', 4)
		p2 = p.transpose(7)
		self.assertEqual(p2.pitch_class, 7)  # G
		self.assertEqual(p2.octave, 4)

	def test_transpose_down(self):
		p = Pitch('C', 4)
		p2 = p.transpose(-12)
		self.assertEqual(p2.name, 'C')
		self.assertEqual(p2.octave, 3)


class TestComparison(unittest.TestCase):
	"""Tests for comparison operators."""

	def test_equality_same(self):
		p1 = Pitch('C', 4)
		p2 = Pitch('C', 4)
		self.assertEqual(p1, p2)

	def test_equality_enharmonic(self):
		p1 = Pitch('C#', 4)
		p2 = Pitch('Db', 4)
		self.assertEqual(p1, p2)

	def test_less_than(self):
		p1 = Pitch('C', 4)
		p2 = Pitch('D', 4)
		self.assertTrue(p1 < p2)

	def test_sorting(self):
		pitches = [Pitch('E', 4), Pitch('C', 4), Pitch('G', 4), Pitch('D', 4)]
		sorted_pitches = sorted(pitches)
		names = [p.name for p in sorted_pitches]
		self.assertEqual(names, ['C', 'D', 'E', 'G'])


class TestPitchesInRange(unittest.TestCase):
	"""Tests for the pitches_in_range generator."""

	def test_one_octave(self):
		low = Pitch('C', 4)
		high = Pitch('C', 5)
		pitches = list(pitches_in_range(low, high))
		self.assertEqual(len(pitches), 13)  # C4 to C5 inclusive

	def test_range_endpoints(self):
		low = Pitch('C', 4)
		high = Pitch('E', 4)
		pitches = list(pitches_in_range(low, high))
		self.assertEqual(pitches[0], low)
		self.assertEqual(pitches[-1], high)


class TestStringRepresentation(unittest.TestCase):
	"""Tests for string representations."""

	def test_str(self):
		p = Pitch('C', 4)
		self.assertEqual(str(p), 'C4')

	def test_str_with_accidental(self):
		p = Pitch('F#', 5)
		self.assertEqual(str(p), 'F#5')

	def test_repr(self):
		p = Pitch('C', 4)
		self.assertEqual(repr(p), "Pitch('C', 4)")


if __name__ == '__main__':
	unittest.main()
