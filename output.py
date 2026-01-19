"""
Output formatters for the twelve_tet melody generator.

Provides text and LilyPond output formats for generated melodies.
"""


def format_text(melody_result, beats_per_chord=4, subdivisions=2):
	"""
	Format melody output as plain text with note names.

	Each chord's notes are on one line, separated by spaces.
	Measures are separated by |.

	Args:
		melody_result: List of (chord, notes) tuples from generator
		beats_per_chord: Beats per chord (for bar line placement)
		subdivisions: Subdivisions per beat

	Returns:
		Formatted string
	"""
	lines = []

	for chord, notes in melody_result:
		# Format notes as "Note4 Note4 ..."
		note_strs = [str(p) for p in notes]

		# Add bar line after each chord
		lines.append(' '.join(note_strs) + ' |')

	# Join all lines, remove trailing |
	output = ' '.join(lines)
	if output.endswith(' |'):
		output = output[:-2]

	return output


def format_text_with_chords(melody_result, beats_per_chord=4, subdivisions=2):
	"""
	Format melody output with chord symbols above notes.

	Args:
		melody_result: List of (chord, notes) tuples from generator
		beats_per_chord: Beats per chord
		subdivisions: Subdivisions per beat

	Returns:
		Formatted multi-line string
	"""
	lines = []

	for chord, notes in melody_result:
		note_strs = [str(p) for p in notes]
		chord_line = str(chord)
		notes_line = ' '.join(note_strs)
		lines.append(f"{chord_line}:\n  {notes_line}")

	return '\n'.join(lines)


def _pitch_to_lilypond(pitch):
	"""
	Convert a Pitch to LilyPond notation.

	LilyPond uses:
	- Lowercase note names
	- 'is' for sharps, 'es' for flats
	- Octave marks: ' raises, , lowers from middle C = c'

	Args:
		pitch: Pitch object

	Returns:
		LilyPond note string
	"""
	name = pitch.name

	# Extract note letter and accidental
	note_letter = name[0].lower()
	accidental = name[1:] if len(name) > 1 else ''

	# Convert accidentals to LilyPond notation
	if accidental in ('#', 's'):
		name = note_letter + 'is'
	elif accidental in ('b', 'f'):
		name = note_letter + 'es'
	else:
		name = note_letter

	# Octave marks: c' is C4, c'' is C5, c is C3, c, is C2
	octave = pitch.octave
	if octave >= 4:
		name += "'" * (octave - 3)
	elif octave <= 2:
		name += "," * (3 - octave)
	# octave 3 gets no marks

	return name


def _chord_to_lilypond(chord):
	"""
	Convert a Chord to LilyPond chord notation.

	Args:
		chord: Chord object

	Returns:
		LilyPond chord symbol string
	"""
	root_name = chord.root_name
	note_letter = root_name[0].lower()
	accidental = root_name[1:] if len(root_name) > 1 else ''

	if accidental in ('#', 's'):
		root = note_letter + 'is'
	elif accidental in ('b', 'f'):
		root = note_letter + 'es'
	else:
		root = note_letter

	quality = chord.quality
	if quality == '':
		return root
	elif quality == 'm':
		return f"{root}:m"
	elif quality == '7':
		return f"{root}:7"
	elif quality == 'maj7':
		return f"{root}:maj7"
	elif quality == 'm7':
		return f"{root}:m7"
	elif quality == 'm7b5':
		return f"{root}:m7.5-"
	elif quality == 'dim7':
		return f"{root}:dim7"
	elif quality == 'dim':
		return f"{root}:dim"
	elif quality == 'aug':
		return f"{root}:aug"
	else:
		return root


def format_lilypond(
	melody_result,
	beats_per_chord=4,
	subdivisions=2,
	title=None,
	tempo=120
):
	"""
	Format melody output as LilyPond source code.

	Args:
		melody_result: List of (chord, notes) tuples from generator
		beats_per_chord: Beats per chord
		subdivisions: Subdivisions per beat
		title: Optional title for the score
		tempo: Tempo in BPM

	Returns:
		LilyPond source code string
	"""
	# Determine note duration
	if subdivisions == 1:
		duration = "4"  # Quarter notes
	elif subdivisions == 2:
		duration = "8"  # Eighth notes
	elif subdivisions == 4:
		duration = "16"  # Sixteenth notes
	else:
		duration = "8"  # Default to eighth

	# Build note lines
	note_lines = []
	chord_lines = []

	for chord, notes in melody_result:
		# Notes with duration
		note_strs = [_pitch_to_lilypond(p) + duration for p in notes]
		note_lines.append(' '.join(note_strs) + ' |')

		# Chord symbol (duration for full measure)
		chord_dur = str(beats_per_chord)
		chord_lines.append(_chord_to_lilypond(chord) + chord_dur)

	notes_content = '\n    '.join(note_lines)
	chords_content = ' '.join(chord_lines)

	# Build the LilyPond document
	title_line = f'  title = "{title}"' if title else '  %title = "Untitled"'

	template = f'''\\version "2.24.0"

\\header {{
{title_line}
}}

\\score {{
  <<
    \\chords {{
      {chords_content}
    }}
    \\relative c' {{
      \\tempo 4 = {tempo}
      \\time {beats_per_chord}/4
      {notes_content}
    }}
  >>
  \\layout {{ }}
  \\midi {{ }}
}}
'''
	return template


def format_output(melody_result, output_format='text', **kwargs):
	"""
	Format melody output in the specified format.

	Args:
		melody_result: List of (chord, notes) tuples
		output_format: 'text', 'text-chords', or 'lilypond'
		**kwargs: Additional arguments for the formatter

	Returns:
		Formatted string
	"""
	# Common rhythm kwargs
	rhythm_kwargs = {
		k: v for k, v in kwargs.items()
		if k in ('beats_per_chord', 'subdivisions')
	}

	if output_format == 'text':
		return format_text(melody_result, **rhythm_kwargs)
	elif output_format == 'text-chords':
		return format_text_with_chords(melody_result, **rhythm_kwargs)
	elif output_format == 'lilypond':
		return format_lilypond(melody_result, **kwargs)
	else:
		raise ValueError(f"Unknown output format: {output_format}")
