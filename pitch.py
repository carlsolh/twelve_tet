"""
Symbolic pitch representation for the twelve_tet library.

Provides the Pitch class for representing musical pitches with note name,
octave, and pitch class. Handles conversion between symbolic representation
and the E-based octave system used by Twelve_TET.
"""

# Standard pitch class numbers (C=0, C#=1, ..., B=11)
NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

# Mapping from note name variants to pitch class (0-11, C=0)
NAME_TO_PC = {
	'C': 0, 'c': 0,
	'C#': 1, 'c#': 1, 'Cs': 1, 'cs': 1, 'Db': 2, 'db': 2, 'Df': 2, 'df': 2,
	'D': 2, 'd': 2,
	'D#': 3, 'd#': 3, 'Ds': 3, 'ds': 3, 'Eb': 4, 'eb': 4, 'Ef': 4, 'ef': 4,
	'E': 4, 'e': 4,
	'F': 5, 'f': 5,
	'F#': 6, 'f#': 6, 'Fs': 6, 'fs': 6, 'Gb': 6, 'gb': 6, 'Gf': 6, 'gf': 6,
	'G': 7, 'g': 7,
	'G#': 8, 'g#': 8, 'Gs': 8, 'gs': 8, 'Ab': 8, 'ab': 8, 'Af': 8, 'af': 8,
	'A': 9, 'a': 9,
	'A#': 10, 'a#': 10, 'As': 10, 'as': 10, 'Bb': 10, 'bb': 10, 'Bf': 10, 'bf': 10,
	'B': 11, 'b': 11,
}

# Fix the mapping - Db=1, Eb=3, etc.
NAME_TO_PC.update({
	'Db': 1, 'db': 1, 'Df': 1, 'df': 1,
	'Eb': 3, 'eb': 3, 'Ef': 3, 'ef': 3,
})

# Mapping from standard pitch class to Twelve_TET octave offset
# Twelve_TET starts octaves on E, so E=0, F=1, ..., D#=11
STANDARD_PC_TO_TET_OFFSET = {
	0: 8,   # C
	1: 9,   # C#
	2: 10,  # D
	3: 11,  # D#
	4: 0,   # E
	5: 1,   # F
	6: 2,   # F#
	7: 3,   # G
	8: 4,   # G#
	9: 5,   # A
	10: 6,  # A#
	11: 7,  # B
}


class Pitch:
	"""
	Represents a musical pitch with note name, octave, and pitch class.

	The pitch class uses standard Western notation where C=0, C#=1, ..., B=11.
	Octave numbering follows scientific pitch notation (A4=440Hz).

	Attributes:
		name: Note name string (e.g., 'C', 'F#', 'Bb')
		octave: Octave number in scientific pitch notation
		pitch_class: Integer 0-11 representing the note within an octave
	"""

	def __init__(self, name, octave):
		"""
		Create a Pitch from note name and octave.

		Args:
			name: Note name (e.g., 'C', 'F#', 'Bb', 'Gb')
			octave: Octave number (e.g., 4 for middle C)

		Raises:
			ValueError: If the note name is not recognized
		"""
		if name not in NAME_TO_PC:
			raise ValueError(f"Unknown note name: {name}")

		self.name = name
		self.octave = octave
		self.pitch_class = NAME_TO_PC[name]

	@classmethod
	def from_pitch_class(cls, pitch_class, octave, prefer_sharp=True):
		"""
		Create a Pitch from pitch class number and octave.

		Args:
			pitch_class: Integer 0-11 (C=0)
			octave: Octave number
			prefer_sharp: If True, use sharps for accidentals; else use flats

		Returns:
			Pitch instance
		"""
		pc = pitch_class % 12
		name = NOTE_NAMES[pc]
		if not prefer_sharp and '#' in name:
			# Convert sharp to flat equivalent
			flat_names = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
			name = flat_names[pc]
		return cls(name, octave)

	@classmethod
	def from_midi(cls, midi_number, prefer_sharp=True):
		"""
		Create a Pitch from MIDI note number.

		MIDI note 60 is middle C (C4), note 69 is A4 (440Hz).

		Args:
			midi_number: MIDI note number (0-127)
			prefer_sharp: If True, use sharps for accidentals

		Returns:
			Pitch instance
		"""
		octave = (midi_number // 12) - 1
		pitch_class = midi_number % 12
		return cls.from_pitch_class(pitch_class, octave, prefer_sharp)

	def to_midi(self):
		"""
		Convert to MIDI note number.

		Returns:
			MIDI note number (integer)
		"""
		return (self.octave + 1) * 12 + self.pitch_class

	def frequency(self, ref=440.0):
		"""
		Get the frequency in Hz using equal temperament.

		Args:
			ref: Reference frequency for A4 (default 440Hz)

		Returns:
			Frequency in Hz
		"""
		# A4 is MIDI note 69
		semitones_from_a4 = self.to_midi() - 69
		return ref * (2 ** (semitones_from_a4 / 12))

	def tet_index(self):
		"""
		Get the index into Twelve_TET.pitches array.

		The Twelve_TET class uses E-based octaves where E is at offset 0
		within each octave. This method converts from standard pitch
		representation to that indexing scheme.

		Returns:
			Index into Twelve_TET.pitches (0-131)
		"""
		tet_offset = STANDARD_PC_TO_TET_OFFSET[self.pitch_class]

		# In Twelve_TET, octaves start on E
		# E4 would be at TET octave 4, but C4 is at TET octave 3 (since C comes after E)
		# The pitches array has A4 (440Hz) at index 53
		# A4: octave 4, pitch_class 9 -> tet_offset 5
		# Index = tet_octave * 12 + tet_offset
		# 53 = tet_octave * 12 + 5 -> tet_octave = 4

		# For notes E-B, tet_octave equals standard octave
		# For notes C-D#, tet_octave equals standard octave - 1
		if self.pitch_class < 4:  # C, C#, D, D#
			tet_octave = self.octave
		else:  # E, F, F#, G, G#, A, A#, B
			tet_octave = self.octave

		# Actually, let's verify with A4:
		# A4 has pitch_class 9, tet_offset 5
		# We need index 53 = tet_octave * 12 + 5
		# So tet_octave = 4
		# That means for A4, tet_octave = octave = 4

		# For C4, pitch_class 0, tet_offset 8
		# C4 should come after B3 in frequency
		# B3: octave 3, pitch_class 11, tet_offset 7
		# B3 index = 3 * 12 + 7 = 43
		# C4 index should be 44 = tet_octave * 12 + 8
		# So tet_octave = 3 for C4
		# This means for C-D# (pc < 4), tet_octave = octave - 1

		if self.pitch_class < 4:  # C, C#, D, D#
			tet_octave = self.octave - 1
		else:  # E, F, F#, G, G#, A, A#, B
			tet_octave = self.octave

		return tet_octave * 12 + tet_offset

	def interval_to(self, other):
		"""
		Calculate the interval in semitones to another pitch.

		Args:
			other: Another Pitch instance

		Returns:
			Number of semitones (positive if other is higher)
		"""
		return other.to_midi() - self.to_midi()

	def transpose(self, semitones):
		"""
		Create a new Pitch transposed by the given interval.

		Args:
			semitones: Number of semitones to transpose (can be negative)

		Returns:
			New Pitch instance
		"""
		new_midi = self.to_midi() + semitones
		# Try to preserve sharp/flat preference
		prefer_sharp = '#' in self.name or 's' in self.name.lower()
		return Pitch.from_midi(new_midi, prefer_sharp=prefer_sharp)

	def __eq__(self, other):
		if not isinstance(other, Pitch):
			return False
		return self.to_midi() == other.to_midi()

	def __lt__(self, other):
		return self.to_midi() < other.to_midi()

	def __le__(self, other):
		return self.to_midi() <= other.to_midi()

	def __hash__(self):
		return hash(self.to_midi())

	def __repr__(self):
		return f"Pitch('{self.name}', {self.octave})"

	def __str__(self):
		return f"{self.name}{self.octave}"


def pitches_in_range(low, high):
	"""
	Generate all pitches in a range (inclusive).

	Args:
		low: Lowest Pitch
		high: Highest Pitch

	Yields:
		Pitch instances from low to high
	"""
	for midi in range(low.to_midi(), high.to_midi() + 1):
		yield Pitch.from_midi(midi)
