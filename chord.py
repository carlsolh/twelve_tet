"""
Chord parsing and chord-scale theory for the twelve_tet library.

Parses jazz-style chord symbols (Dm7, G7, Cmaj7) and provides chord tones
and associated scales based on chord-scale theory.
"""

import re
from pitch import Pitch, NAME_TO_PC

# Chord quality definitions: intervals from root (in semitones)
# Using standard jazz chord voicings
CHORD_TONES = {
	# Triads
	'': [0, 4, 7],              # Major: R, 3, 5
	'm': [0, 3, 7],             # Minor: R, b3, 5
	'dim': [0, 3, 6],           # Diminished: R, b3, b5
	'aug': [0, 4, 8],           # Augmented: R, 3, #5

	# Seventh chords
	'7': [0, 4, 7, 10],         # Dominant 7: R, 3, 5, b7
	'maj7': [0, 4, 7, 11],      # Major 7: R, 3, 5, 7
	'm7': [0, 3, 7, 10],        # Minor 7: R, b3, 5, b7
	'm7b5': [0, 3, 6, 10],      # Half-diminished: R, b3, b5, b7
	'dim7': [0, 3, 6, 9],       # Diminished 7: R, b3, b5, bb7
}

# Scale intervals from root (chord-scale theory mappings)
# Each scale is a list of semitone steps from the root
CHORD_SCALES = {
	# Major family
	'': 'ionian',
	'maj7': 'ionian',

	# Minor family
	'm': 'dorian',
	'm7': 'dorian',

	# Dominant family
	'7': 'mixolydian',

	# Diminished family
	'dim': 'locrian',
	'm7b5': 'locrian',
	'dim7': 'diminished',  # Symmetric diminished (whole-half)

	# Augmented
	'aug': 'lydian',
}

# Scale patterns as semitone intervals from root
SCALE_PATTERNS = {
	'ionian': [0, 2, 4, 5, 7, 9, 11],       # Major scale
	'dorian': [0, 2, 3, 5, 7, 9, 10],       # Minor with raised 6
	'phrygian': [0, 1, 3, 5, 7, 8, 10],     # Minor with lowered 2
	'lydian': [0, 2, 4, 6, 7, 9, 11],       # Major with raised 4
	'mixolydian': [0, 2, 4, 5, 7, 9, 10],   # Major with lowered 7
	'aeolian': [0, 2, 3, 5, 7, 8, 10],      # Natural minor
	'locrian': [0, 1, 3, 5, 6, 8, 10],      # Diminished with lowered 2, 5
	'diminished': [0, 2, 3, 5, 6, 8, 9, 11],  # Symmetric whole-half
}


class Chord:
	"""
	Represents a chord with root, quality, and associated scale.

	Attributes:
		root_name: Name of the root note (e.g., 'C', 'F#', 'Bb')
		root_pc: Pitch class of root (0-11, C=0)
		quality: Chord quality string (e.g., '', 'm7', 'maj7')
		symbol: Original chord symbol string
	"""

	# Regex to parse chord symbols
	# Matches: root note + optional accidental + quality
	CHORD_PATTERN = re.compile(
		r'^([A-Ga-g])([#bs]?)(m7b5|maj7|dim7|aug|dim|m7|m|7)?$'
	)

	def __init__(self, symbol):
		"""
		Create a Chord from a chord symbol string.

		Args:
			symbol: Jazz-style chord symbol (e.g., 'Dm7', 'G7', 'Cmaj7')

		Raises:
			ValueError: If the chord symbol cannot be parsed
		"""
		self.symbol = symbol
		match = self.CHORD_PATTERN.match(symbol)

		if not match:
			raise ValueError(f"Cannot parse chord symbol: {symbol}")

		root_letter = match.group(1).upper()
		accidental = match.group(2) or ''
		self.quality = match.group(3) or ''

		# Convert accidental to standard form
		if accidental in ('s', '#'):
			accidental = '#'
		elif accidental in ('b', 'f'):
			accidental = 'b'

		self.root_name = root_letter + accidental

		# Get pitch class for root
		if self.root_name not in NAME_TO_PC:
			raise ValueError(f"Unknown root note: {self.root_name}")

		self.root_pc = NAME_TO_PC[self.root_name]

		# Validate quality
		if self.quality not in CHORD_TONES:
			raise ValueError(f"Unknown chord quality: {self.quality}")

	@property
	def chord_tones(self):
		"""
		Get chord tone intervals relative to root.

		Returns:
			List of semitone intervals from root (e.g., [0, 4, 7, 10] for dom7)
		"""
		return CHORD_TONES[self.quality]

	@property
	def chord_tone_pcs(self):
		"""
		Get chord tones as pitch classes.

		Returns:
			List of pitch classes (0-11) for each chord tone
		"""
		return [(self.root_pc + interval) % 12 for interval in self.chord_tones]

	@property
	def scale_name(self):
		"""
		Get the name of the associated scale (chord-scale theory).

		Returns:
			Scale name string (e.g., 'dorian', 'mixolydian')
		"""
		return CHORD_SCALES[self.quality]

	@property
	def scale_intervals(self):
		"""
		Get scale intervals relative to root.

		Returns:
			List of semitone intervals from root for the associated scale
		"""
		return SCALE_PATTERNS[self.scale_name]

	@property
	def scale_pcs(self):
		"""
		Get scale tones as pitch classes.

		Returns:
			List of pitch classes (0-11) for each scale tone
		"""
		return [(self.root_pc + interval) % 12 for interval in self.scale_intervals]

	def is_chord_tone(self, pitch_class):
		"""
		Check if a pitch class is a chord tone.

		Args:
			pitch_class: Integer 0-11

		Returns:
			True if the pitch class is a chord tone
		"""
		return (pitch_class % 12) in self.chord_tone_pcs

	def is_scale_tone(self, pitch_class):
		"""
		Check if a pitch class is in the associated scale.

		Args:
			pitch_class: Integer 0-11

		Returns:
			True if the pitch class is a scale tone
		"""
		return (pitch_class % 12) in self.scale_pcs

	def is_avoid_note(self, pitch_class):
		"""
		Check if a pitch class is an avoid note.

		Avoid notes are typically a half-step above a chord tone
		(except the 7th, where the half-step below is an avoid).

		Args:
			pitch_class: Integer 0-11

		Returns:
			True if the pitch class should generally be avoided
		"""
		pc = pitch_class % 12

		# If it's a chord tone or not in scale, it's not an "avoid"
		if self.is_chord_tone(pc):
			return False
		if not self.is_scale_tone(pc):
			return False

		# Check if it's a half-step above any chord tone (except 7th)
		chord_pcs = self.chord_tone_pcs
		for i, ct in enumerate(chord_pcs):
			# Skip the 7th (index 3 in seventh chords)
			if i == 3 and len(chord_pcs) == 4:
				continue
			# Half-step above chord tone
			if pc == (ct + 1) % 12:
				return True

		return False

	def categorize_pitch(self, pitch_class):
		"""
		Categorize a pitch class relative to this chord.

		Args:
			pitch_class: Integer 0-11

		Returns:
			String category: 'chord', 'scale', 'avoid', or 'chromatic'
		"""
		pc = pitch_class % 12

		if self.is_chord_tone(pc):
			return 'chord'
		elif self.is_avoid_note(pc):
			return 'avoid'
		elif self.is_scale_tone(pc):
			return 'scale'
		else:
			return 'chromatic'

	def root_pitch(self, octave=4):
		"""
		Get the root as a Pitch object.

		Args:
			octave: Octave number (default 4)

		Returns:
			Pitch instance for the root
		"""
		return Pitch(self.root_name, octave)

	def __repr__(self):
		return f"Chord('{self.symbol}')"

	def __str__(self):
		return self.symbol


def parse_progression(progression_str):
	"""
	Parse a chord progression string into a list of Chords.

	Args:
		progression_str: Space-separated chord symbols (e.g., "Dm7 G7 Cmaj7")

	Returns:
		List of Chord instances
	"""
	symbols = progression_str.split()
	return [Chord(symbol) for symbol in symbols]
