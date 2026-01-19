"""Tests for the melody module."""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from melody import (
	MelodyGenerator, generate_melody,
	get_contour_modifier, get_beat_modifier, WEIGHTS
)
from pitch import Pitch
from chord import Chord


class TestContourModifier(unittest.TestCase):
	"""Tests for contour weight modifiers."""

	def test_stepwise_preferred(self):
		"""Half-step and whole-step should have high modifiers."""
		self.assertGreater(get_contour_modifier(1), 1.0)
		self.assertGreater(get_contour_modifier(2), 1.0)

	def test_large_leap_penalized(self):
		"""Octave and larger should be penalized."""
		self.assertLess(get_contour_modifier(12), 1.0)
		self.assertLess(get_contour_modifier(14), 1.0)

	def test_repeated_note_reduced(self):
		"""Repeated notes should have reduced weight."""
		self.assertLess(get_contour_modifier(0), 1.0)

	def test_negative_interval_same_as_positive(self):
		"""Descending intervals should have same modifier as ascending."""
		self.assertEqual(get_contour_modifier(-2), get_contour_modifier(2))
		self.assertEqual(get_contour_modifier(-7), get_contour_modifier(7))


class TestBeatModifier(unittest.TestCase):
	"""Tests for beat strength modifiers."""

	def test_beat_one_strong(self):
		"""Beat 1 should strongly prefer chord tones."""
		chord_mod, scale_mod = get_beat_modifier(0, 2, 4)
		self.assertGreater(chord_mod, 1.0)
		self.assertLess(scale_mod, 1.0)

	def test_beat_three_moderately_strong(self):
		"""Beat 3 in 4/4 should moderately prefer chord tones."""
		# Beat 3 is at subdivision index 4 (with 2 subdivisions per beat)
		chord_mod, scale_mod = get_beat_modifier(4, 2, 4)
		self.assertGreater(chord_mod, 1.0)

	def test_weak_beats_neutral(self):
		"""Beat 2 should be neutral."""
		chord_mod, scale_mod = get_beat_modifier(2, 2, 4)
		self.assertEqual(chord_mod, 1.0)
		self.assertEqual(scale_mod, 1.0)


class TestMelodyGeneratorInit(unittest.TestCase):
	"""Tests for MelodyGenerator initialization."""

	def test_default_range(self):
		gen = MelodyGenerator()
		self.assertEqual(str(gen.low), 'E3')
		self.assertEqual(str(gen.high), 'E5')

	def test_custom_range(self):
		gen = MelodyGenerator(low=Pitch('C', 4), high=Pitch('C', 6))
		self.assertEqual(str(gen.low), 'C4')
		self.assertEqual(str(gen.high), 'C6')

	def test_default_rhythm(self):
		gen = MelodyGenerator()
		self.assertEqual(gen.beats_per_chord, 4)
		self.assertEqual(gen.subdivisions, 2)

	def test_custom_rhythm(self):
		gen = MelodyGenerator(beats_per_chord=2, subdivisions=4)
		self.assertEqual(gen.beats_per_chord, 2)
		self.assertEqual(gen.subdivisions, 4)


class TestWeightCalculation(unittest.TestCase):
	"""Tests for weight calculation."""

	def test_chord_tones_highest_weight(self):
		gen = MelodyGenerator(seed=42)
		chord = Chord('Cmaj7')
		weights = gen.calculate_weights(chord)

		# Find weights for chord tones vs scale tones
		chord_weights = []
		scale_weights = []
		for pitch, weight in weights:
			category = chord.categorize_pitch(pitch.pitch_class)
			if category == 'chord':
				chord_weights.append(weight)
			elif category == 'scale':
				scale_weights.append(weight)

		# Average chord tone weight should exceed scale tone weight
		avg_chord = sum(chord_weights) / len(chord_weights)
		avg_scale = sum(scale_weights) / len(scale_weights)
		self.assertGreater(avg_chord, avg_scale)

	def test_contour_affects_weights(self):
		gen = MelodyGenerator(seed=42)
		chord = Chord('C')
		prev_pitch = Pitch('C', 4)

		weights_no_prev = gen.calculate_weights(chord)
		weights_with_prev = gen.calculate_weights(chord, prev_pitch)

		# Weights should differ when previous pitch is considered
		dict_no_prev = {str(p): w for p, w in weights_no_prev}
		dict_with_prev = {str(p): w for p, w in weights_with_prev}

		# Nearby pitches should have different weights
		self.assertNotEqual(dict_no_prev['D4'], dict_with_prev['D4'])


class TestPitchSelection(unittest.TestCase):
	"""Tests for weighted pitch selection."""

	def test_select_returns_pitch(self):
		gen = MelodyGenerator(seed=42)
		chord = Chord('C')
		weights = gen.calculate_weights(chord)
		pitch = gen.select_pitch(weights)
		self.assertIsInstance(pitch, Pitch)

	def test_selection_in_range(self):
		gen = MelodyGenerator(seed=42)
		chord = Chord('C')
		weights = gen.calculate_weights(chord)

		for _ in range(20):
			pitch = gen.select_pitch(weights)
			self.assertGreaterEqual(pitch, gen.low)
			self.assertLessEqual(pitch, gen.high)


class TestMelodyGeneration(unittest.TestCase):
	"""Tests for melody generation."""

	def test_generate_for_chord_correct_length(self):
		gen = MelodyGenerator(beats_per_chord=4, subdivisions=2, seed=42)
		chord = Chord('Dm7')
		notes = gen.generate_for_chord(chord)
		self.assertEqual(len(notes), 8)  # 4 beats * 2 subdivisions

	def test_generate_for_chord_custom_rhythm(self):
		gen = MelodyGenerator(beats_per_chord=2, subdivisions=4, seed=42)
		chord = Chord('G7')
		notes = gen.generate_for_chord(chord)
		self.assertEqual(len(notes), 8)  # 2 beats * 4 subdivisions

	def test_generate_progression(self):
		gen = MelodyGenerator(seed=42)
		result = gen.generate('Dm7 G7 Cmaj7')
		self.assertEqual(len(result), 3)

		for chord, notes in result:
			self.assertIsInstance(chord, Chord)
			self.assertEqual(len(notes), 8)

	def test_generate_with_chord_objects(self):
		gen = MelodyGenerator(seed=42)
		chords = [Chord('Am7'), Chord('D7')]
		result = gen.generate(chords)
		self.assertEqual(len(result), 2)

	def test_all_notes_in_range(self):
		gen = MelodyGenerator(seed=42)
		result = gen.generate('Dm7 G7 Cmaj7')

		for chord, notes in result:
			for note in notes:
				self.assertGreaterEqual(note, gen.low)
				self.assertLessEqual(note, gen.high)


class TestReproducibility(unittest.TestCase):
	"""Tests for seed-based reproducibility."""

	def test_same_seed_same_result(self):
		gen1 = MelodyGenerator(seed=12345)
		gen2 = MelodyGenerator(seed=12345)

		result1 = gen1.generate('Dm7 G7 Cmaj7')
		result2 = gen2.generate('Dm7 G7 Cmaj7')

		for (c1, n1), (c2, n2) in zip(result1, result2):
			self.assertEqual([str(p) for p in n1], [str(p) for p in n2])

	def test_different_seed_different_result(self):
		gen1 = MelodyGenerator(seed=111)
		gen2 = MelodyGenerator(seed=222)

		result1 = gen1.generate('Cmaj7')
		result2 = gen2.generate('Cmaj7')

		notes1 = [str(p) for p in result1[0][1]]
		notes2 = [str(p) for p in result2[0][1]]

		# Very unlikely to be identical with different seeds
		self.assertNotEqual(notes1, notes2)


class TestConvenienceFunction(unittest.TestCase):
	"""Tests for the generate_melody convenience function."""

	def test_basic_usage(self):
		result = generate_melody('Dm7 G7 Cmaj7', seed=42)
		self.assertEqual(len(result), 3)

	def test_with_options(self):
		result = generate_melody(
			'Am7',
			beats_per_chord=2,
			subdivisions=4,
			seed=42
		)
		self.assertEqual(len(result[0][1]), 8)

	def test_custom_range(self):
		result = generate_melody(
			'C',
			low=Pitch('C', 5),
			high=Pitch('C', 6),
			seed=42
		)

		for chord, notes in result:
			for note in notes:
				self.assertGreaterEqual(note.to_midi(), 72)  # C5
				self.assertLessEqual(note.to_midi(), 84)  # C6


class TestChordToneProbability(unittest.TestCase):
	"""Statistical tests for chord tone probability."""

	def test_chord_tones_prevalent(self):
		"""Chord tones should appear more often than random chance."""
		gen = MelodyGenerator(seed=42)

		# Generate a lot of notes over Cmaj7
		chord = Chord('Cmaj7')
		all_notes = []
		for _ in range(50):
			notes = gen.generate_for_chord(chord)
			all_notes.extend(notes)

		# Count chord tones
		chord_tone_count = sum(
			1 for p in all_notes if chord.is_chord_tone(p.pitch_class)
		)

		# Chord tones are 4 out of 12 pitch classes = 33% random chance
		# With weighting, should be significantly higher
		percentage = chord_tone_count / len(all_notes)
		self.assertGreater(percentage, 0.4)  # Should be well above 33%


if __name__ == '__main__':
	unittest.main()
