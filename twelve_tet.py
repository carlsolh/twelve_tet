class PitchClass():
	def __init__(self, pitch):
		pass
	
class Twelve_TET():
	def __init__(self, ref=440.):
		self.pitches = []
		self.classes = dict(
			e = [],
			f = [],
			fs = [],
			gf = [],
			g = [],
			gs = [],
			af = [],
			a = [],
			az = [],
			bf = [],
			b = [],
			c = [],
			cs = [],
			df = [],
			d = [],
			ds = [],
			ef = []
		)

		for n in range(0,132):
			self.pitches.append(ref * ((2 ** (1.0/12)) ** (n - 53)))

		for octave in range(0,11):
			self.classes['e'].append(self.pitches[octave * 12])
			self.classes['f'].append(self.pitches[octave * 12 + 1])
			self.classes['fs'].append(self.pitches[octave * 12 + 2])
			self.classes['gf'].append(self.pitches[octave * 12 + 2])
			self.classes['g'].append(self.pitches[octave * 12 + 3])
			self.classes['gs'].append(self.pitches[octave * 12 + 4])
			self.classes['af'].append(self.pitches[octave * 12 + 4])
			self.classes['a'].append(self.pitches[octave * 12 + 5])
			self.classes['az'].append(self.pitches[octave * 12 + 6])
			self.classes['bf'].append(self.pitches[octave * 12 + 6])
			self.classes['b'].append(self.pitches[octave * 12 + 7])
			self.classes['c'].append(self.pitches[octave * 12 + 8])
			self.classes['cs'].append(self.pitches[octave * 12 + 9])
			self.classes['df'].append(self.pitches[octave * 12 + 9])
			self.classes['d'].append(self.pitches[octave * 12 + 10])
			self.classes['ds'].append(self.pitches[octave * 12 + 11])
			self.classes['ef'].append(self.pitches[octave * 12 + 11])

		self.modes = dict(
			ionian     = [ 2, 2, 1, 2, 2, 2, 1 ],
			dorian     = [ 2, 1, 2, 2, 2, 1, 2 ],
			phrygian   = [ 1, 2, 2, 2, 1, 2, 2 ],
			lydian     = [ 2, 2, 2, 1, 2, 2, 1 ],
			mixolydian = [ 2, 2, 1, 2, 2, 1, 2 ],
			aeolian    = [ 2, 1, 2, 2, 1, 2, 2 ],
			locrian    = [ 1, 2, 2, 1, 2, 2, 2 ]
		)

	def scale(self, key=0, mode=False):
		if not mode:
			steps = self.modes['ionian']
		else:
			steps = mode
		scale = []
		index = key % 12
		scale.append(self.pitches[index])
		stps = []
		for n in range(0,10):
			stps.extend(steps)
		for step in stps:
			index += step
			if index >= len(self.pitches):
				break
			scale.append(self.pitches[index])
			
		return scale
