"""
Melody generation engine for the twelve_tet library.

Generates weighted-random melodies over chord progressions using
chord-scale theory principles.
"""

import random
from pitch import Pitch, pitches_in_range
from chord import Chord, parse_progression

# Base weights for pitch categories
WEIGHTS = {
	'chord': 1.0,       # Chord tones: strong targets
	'scale': 0.4,       # Scale tones: passing tones
	'chromatic': 0.15,  # Chromatic approaches
	'avoid': 0.05,      # Avoid notes: clashing tones
}

# Contour modifiers based on interval size (semitones)
CONTOUR_MODIFIERS = {
	0: 0.5,    # Repeated note: less preferred
	1: 1.3,    # Half-step: stepwise, preferred
	2: 1.3,    # Whole-step: stepwise, preferred
	3: 1.0,    # Minor 3rd: acceptable leap
	4: 1.0,    # Major 3rd: acceptable leap
	5: 0.8,    # Perfect 4th: moderate leap
	6: 0.7,    # Tritone: less common
	7: 0.8,    # Perfect 5th: moderate leap
}
# Larger intervals get penalized
DEFAULT_LARGE_LEAP_MODIFIER = 0.4


def get_contour_modifier(interval):
	"""
	Get the contour weight modifier for an interval.

	Prefers stepwise motion and penalizes large leaps.

	Args:
		interval: Interval in semitones (can be negative)

	Returns:
		Weight modifier (float)
	"""
	abs_interval = abs(interval)
	return CONTOUR_MODIFIERS.get(abs_interval, DEFAULT_LARGE_LEAP_MODIFIER)


def get_beat_modifier(beat_index, subdivisions_per_beat, beats_per_measure):
	"""
	Get the beat strength modifier for a position.

	Strong beats (1, 3 in 4/4) prefer chord tones.

	Args:
		beat_index: Current subdivision index within the measure
		subdivisions_per_beat: Number of subdivisions per beat
		beats_per_measure: Number of beats per measure

	Returns:
		Tuple of (chord_modifier, scale_modifier)
	"""
	beat_number = (beat_index // subdivisions_per_beat) + 1

	# Strong beats: 1 and 3 in 4/4
	if beat_number == 1:
		return (1.5, 0.8)  # Strongly prefer chord tones
	elif beats_per_measure >= 4 and beat_number == 3:
		return (1.3, 0.9)  # Moderately prefer chord tones
	else:
		return (1.0, 1.0)  # Neutral


class MelodyGenerator:
	"""
	Generates melodies over chord progressions using weighted random selection.

	Attributes:
		low: Lowest allowed pitch
		high: Highest allowed pitch
		beats_per_chord: Number of beats for each chord
		subdivisions: Number of notes per beat (1=quarter, 2=eighth, etc.)
		rng: Random number generator
	"""

	def __init__(
		self,
		low=None,
		high=None,
		beats_per_chord=4,
		subdivisions=2,
		seed=None
	):
		"""
		Initialize the melody generator.

		Args:
			low: Lowest pitch (default E3)
			high: Highest pitch (default E5)
			beats_per_chord: Beats per chord (default 4)
			subdivisions: Notes per beat (default 2 for eighth notes)
			seed: Random seed for reproducibility (optional)
		"""
		self.low = low or Pitch('E', 3)
		self.high = high or Pitch('E', 5)
		self.beats_per_chord = beats_per_chord
		self.subdivisions = subdivisions

		self.rng = random.Random(seed)

		# Precompute available pitches
		self._pitches = list(pitches_in_range(self.low, self.high))

	def calculate_weights(self, chord, prev_pitch=None, beat_index=0):
		"""
		Calculate selection weights for all candidate pitches.

		Args:
			chord: Current Chord
			prev_pitch: Previous pitch for contour calculation (optional)
			beat_index: Position within measure for beat weighting

		Returns:
			List of (pitch, weight) tuples
		"""
		weights = []
		beat_mod = get_beat_modifier(
			beat_index, self.subdivisions, self.beats_per_chord
		)

		for pitch in self._pitches:
			# Base weight from pitch category
			category = chord.categorize_pitch(pitch.pitch_class)
			base_weight = WEIGHTS[category]

			# Apply beat modifier
			if category == 'chord':
				weight = base_weight * beat_mod[0]
			elif category == 'scale':
				weight = base_weight * beat_mod[1]
			else:
				weight = base_weight

			# Apply contour modifier if we have a previous pitch
			if prev_pitch is not None:
				interval = prev_pitch.interval_to(pitch)
				contour_mod = get_contour_modifier(interval)
				weight *= contour_mod

			weights.append((pitch, weight))

		return weights

	def select_pitch(self, weights):
		"""
		Select a pitch using weighted random selection.

		Args:
			weights: List of (pitch, weight) tuples

		Returns:
			Selected Pitch
		"""
		pitches, probs = zip(*weights)
		total = sum(probs)
		normalized = [p / total for p in probs]

		r = self.rng.random()
		cumulative = 0
		for pitch, prob in zip(pitches, normalized):
			cumulative += prob
			if r <= cumulative:
				return pitch

		# Fallback (shouldn't reach here)
		return pitches[-1]

	def generate_for_chord(self, chord, prev_pitch=None):
		"""
		Generate melody notes for a single chord.

		Args:
			chord: Chord to generate over
			prev_pitch: Last pitch from previous chord (optional)

		Returns:
			List of Pitch objects
		"""
		notes = []
		current_pitch = prev_pitch
		notes_count = self.beats_per_chord * self.subdivisions

		for i in range(notes_count):
			weights = self.calculate_weights(chord, current_pitch, i)
			pitch = self.select_pitch(weights)
			notes.append(pitch)
			current_pitch = pitch

		return notes

	def generate(self, progression):
		"""
		Generate a complete melody over a chord progression.

		Args:
			progression: List of Chord objects or progression string

		Returns:
			List of (chord, notes) tuples where notes is a list of Pitch
		"""
		if isinstance(progression, str):
			progression = parse_progression(progression)

		result = []
		prev_pitch = None

		for chord in progression:
			notes = self.generate_for_chord(chord, prev_pitch)
			result.append((chord, notes))
			if notes:
				prev_pitch = notes[-1]

		return result


def generate_melody(
	progression,
	beats_per_chord=4,
	subdivisions=2,
	seed=None,
	low=None,
	high=None
):
	"""
	Convenience function to generate a melody over a progression.

	Args:
		progression: Chord progression string (e.g., "Dm7 G7 Cmaj7")
		beats_per_chord: Beats per chord (default 4)
		subdivisions: Notes per beat (default 2)
		seed: Random seed (optional)
		low: Lowest pitch (default E3)
		high: Highest pitch (default E5)

	Returns:
		List of (chord, notes) tuples
	"""
	generator = MelodyGenerator(
		low=low,
		high=high,
		beats_per_chord=beats_per_chord,
		subdivisions=subdivisions,
		seed=seed
	)
	return generator.generate(progression)
