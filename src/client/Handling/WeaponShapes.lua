--[[
	WeaponShapes (ModuleScript, client only)

	Made by tools/animations/measure_weapons.py from the models of the weapons: do not edit. Places
	are in studs of the model (+X to the muzzle, +Y up, +Z to the right). For each weapon:
		butt    the middle of its rear end
		eye     how far from the sight the eye has to be at least, in studs of the hands, for the rear
		        of the weapon not to cover the view
		stock   how far from the sight its stock begins, if it is so high that the eye would be inside
		over    how much higher than the sight the eye goes, in the same studs, for the weapon not to cover
		        what it aims at
		mag     its magazine: the way it comes out, where it is grabbed, its top, the upper corner of its
		        front, and its size
		parts   what moves: where it is grabbed, how far it slides back, and what it turns around
]]

local v = Vector3.new

return {
	AA12 = {
		butt = v(-1.781, -0.353, 0),
		eye = 0.42,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.333, -1.466, 0),
			size = v(1.066, 1.43, 0.442),
			top = v(1.332, -0.423, 0),
			front = v(1.547, -0.494, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.048, 0.169, -0.216), stroke = 0.585, pivot = v(2.047, 0.169, -0.175) },
			Bolt = { at = v(1.365, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	ACR = {
		butt = v(-1.555, -0.303, 0),
		eye = 0.55,
		mag = {
			axis = v(0.061, -0.998, 0),
			grab = v(1.275, -1.238, 0),
			size = v(0.548, 1.304, 0.169),
			top = v(1.157, -0.287, 0),
			front = v(1.362, -0.352, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.145, 0.026, -0.217), stroke = 0.78, pivot = v(2.145, 0.026, -0.143) },
			Bolt = { at = v(0.748, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	AK12 = {
		butt = v(-1.531, -0.299, 0),
		eye = 1.30,
		stock = 1.23,
		over = 0.060,
		mag = {
			axis = v(0.151, -0.989, 0),
			grab = v(1.517, -1.491, 0),
			size = v(0.646, 1.517, 0.186),
			top = v(1.262, -0.383, 0),
			front = v(1.446, -0.459, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	AK47 = {
		butt = v(-1.672, -0.504, 0),
		eye = 1.30,
		over = 0.036,
		mag = {
			axis = v(0.183, -0.983, 0),
			grab = v(1.553, -1.479, 0),
			size = v(0.698, 1.503, 0.192),
			top = v(1.262, -0.381, 0),
			front = v(1.454, -0.457, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	AK74M = {
		butt = v(-1.667, -0.472, 0),
		eye = 1.30,
		over = 0.036,
		mag = {
			axis = v(0.151, -0.989, 0),
			grab = v(1.517, -1.491, 0),
			size = v(0.646, 1.517, 0.186),
			top = v(1.262, -0.383, 0),
			front = v(1.446, -0.459, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	AKM = {
		butt = v(-1.663, -0.481, 0),
		eye = 1.30,
		over = 0.044,
		mag = {
			axis = v(0.174, -0.985, 0),
			grab = v(1.558, -1.484, 0),
			size = v(0.728, 1.554, 0.192),
			top = v(1.261, -0.35, 0),
			front = v(1.452, -0.428, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.157, 0.039, 0.195), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	AKS74U = {
		butt = v(-1.54, -0.415, 0),
		eye = 1.30,
		over = 0.036,
		mag = {
			axis = v(0.151, -0.989, 0),
			grab = v(1.517, -1.491, 0),
			size = v(0.646, 1.517, 0.186),
			top = v(1.262, -0.383, 0),
			front = v(1.446, -0.459, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	APC9 = {
		butt = v(-1.484, -0.288, 0),
		eye = 0.74,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.995, -1.098, 0),
			size = v(0.293, 1.144, 0.156),
			top = v(0.995, -0.263, 0),
			front = v(1.125, -0.32, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.046, 0.126, 0), stroke = 0.52, pivot = v(0, 0.091, 0) },
		},
	},
	ARX160 = {
		butt = v(-1.555, -0.303, 0),
		eye = 0.55,
		mag = {
			axis = v(0.061, -0.998, 0),
			grab = v(1.275, -1.238, 0),
			size = v(0.548, 1.304, 0.169),
			top = v(1.157, -0.287, 0),
			front = v(1.362, -0.352, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.95, 0.026, -0.217), stroke = 0.78, pivot = v(1.95, 0.026, -0.143) },
			Bolt = { at = v(0.748, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	ASVal = {
		butt = v(-1.534, -0.408, 0),
		eye = 1.31,
		over = 0.028,
		mag = {
			axis = v(0.031, -1, 0),
			grab = v(1.314, -1.136, 0),
			size = v(0.536, 1.113, 0.199),
			top = v(1.261, -0.323, 0),
			front = v(1.488, -0.379, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	AT4 = {
		butt = v(-0.058, 0, 0),
		eye = 2.56,
		over = 0.056,
		mag = {
			axis = v(0, -1, 0),
			grab = v(5.629, -0.188, 0),
			size = v(1.69, 0.494, 0.494),
			top = v(5.629, 0.173, 0),
			front = v(6.474, 0.148, 0),
		},
		parts = {
			CockingLever = { at = v(3.198, 0.299, -0.27), stroke = 0.5, pivot = v(3.055, 0.325, -0.247) },
		},
	},
	AUGA3 = {
		butt = v(0.074, -0.293, 0),
		eye = 0.49,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.429, -1.296, 0),
			size = v(0.514, 1.369, 0.173),
			top = v(1.365, -0.296, 0),
			front = v(1.573, -0.365, 0),
		},
		parts = {
			ChargingHandle = { at = v(3.115, 0.039, -0.212), stroke = 0.975, pivot = v(3.114, 0.039, -0.163) },
			Bolt = { at = v(1.202, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	AWM = {
		butt = v(-2.841, -0.405, 0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.845, -0.652, 0),
			size = v(0.513, 0.637, 0.195),
			top = v(0.845, -0.187, 0),
			front = v(1.086, -0.218, 0),
		},
		parts = {
			Bolt = { at = v(0.224, -0.082, 0.339), stroke = 0.715, pivot = v(0, 0, 0) },
		},
	},
	AXMC = {
		butt = v(-2.588, -0.401, -0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.845, -0.71, 0),
			size = v(0.513, 0.689, 0.195),
			top = v(0.845, -0.207, 0),
			front = v(1.086, -0.242, 0),
		},
		parts = {
			Bolt = { at = v(0.257, -0.082, 0.339), stroke = 0.728, pivot = v(0, 0, 0) },
		},
	},
	Anzio20mm = {
		butt = v(-3.028, -0.488, 0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.56, -0.855, 0),
			size = v(1.157, 0.78, 0.317),
			top = v(1.56, -0.286, 0),
			front = v(2.112, -0.325, 0),
		},
		parts = {
			Bolt = { at = v(0.39, 0, 0.643), stroke = 1.69, pivot = v(0, 0, 0) },
		},
	},
	BarrettM82 = {
		butt = v(-2.315, -0.477, 0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(2.418, -1.156, 0),
			size = v(0.819, 1.092, 0.264),
			top = v(2.418, -0.359, 0),
			front = v(2.808, -0.413, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.696, 0.013, 0.262), stroke = 0.975, pivot = v(1.696, 0.013, 0.247) },
			Bolt = { at = v(1.56, 0.006, -0.001), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	BenelliM4 = {
		butt = v(-2.01, -0.318, 0),
		eye = 1.15,
		stock = 0.64,
		parts = {
			ChargingHandle = { at = v(1.046, -0.014, 0.158), stroke = 0.52, pivot = v(1.046, -0.013, 0.156) },
			Bolt = { at = v(0.979, -0.013, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			Forend = { at = v(2.321, -0.325, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			Shell = { at = v(1.004, -0.302, 0), stroke = 0.5, pivot = v(0.975, -0.273, 0) },
		},
	},
	BerettaM9 = {
		butt = v(-0.06, -0.336, 0),
		eye = 0.43,
		over = 0.004,
		mag = {
			axis = v(-0.276, -0.961, 0),
			grab = v(0.033, -0.724, -0),
			size = v(0.406, 0.749, 0.159),
			top = v(0.196, -0.177, 0),
			front = v(0.294, -0.215, 0),
		},
		parts = {
			SlideStop = { at = v(0.474, -0.088, -0.082), stroke = 0.5, pivot = v(0.403, -0.085, -0.078) },
			Slide = { at = v(0.273, 0.107, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.764, -0.016, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	Bizon = {
		butt = v(-1.54, -0.415, 0),
		eye = 1.30,
		over = 0.004,
		mag = {
			axis = v(0, -1, 0),
			grab = v(2.475, -0.382, 0),
			size = v(1.96, 0.39, 0.39),
			top = v(2.475, -0.098, -0),
			front = v(3.455, -0.117, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	Bren2 = {
		butt = v(-1.582, -0.303, 0),
		eye = 0.55,
		mag = {
			axis = v(0.061, -0.998, 0),
			grab = v(1.275, -1.238, 0),
			size = v(0.548, 1.304, 0.169),
			top = v(1.157, -0.287, 0),
			front = v(1.362, -0.352, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.885, 0.026, -0.217), stroke = 0.78, pivot = v(1.885, 0.026, -0.143) },
			Bolt = { at = v(0.748, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	CZ75SP01 = {
		butt = v(-0.052, -0.341, 0),
		eye = 0.45,
		mag = {
			axis = v(-0.292, -0.956, 0),
			grab = v(0.072, -0.699, 0),
			size = v(0.42, 0.703, 0.125),
			top = v(0.237, -0.186, 0),
			front = v(0.344, -0.221, 0),
		},
		parts = {
			SlideStop = { at = v(0.507, -0.078, -0.094), stroke = 0.5, pivot = v(0.442, -0.078, -0.092) },
			Slide = { at = v(0.268, 0.098, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.736, 0.018, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	ChiappaRhino = {
		butt = v(-0.364, -0.549, 0),
		eye = 0.39,
		parts = {
			Rounds = { at = v(0.099, 0.057, 0), stroke = 0.5, pivot = v(0, 0.057, 0) },
			Cylinder = { at = v(0.125, 0.057, 0), stroke = 0.5, pivot = v(0, 0.057, 0) },
			EjectorRod = { at = v(0.206, 0.057, 0), stroke = 0.5, pivot = v(0, 0.057, 0) },
			Crane = { at = v(0.291, 0.057, 0), stroke = 0.5, pivot = v(0.305, 0.057, 0) },
		},
	},
	ColtPython = {
		butt = v(-0.332, -0.551, 0),
		eye = 0.49,
		over = 0.008,
		parts = {
			Rounds = { at = v(0.099, -0.061, 0), stroke = 0.5, pivot = v(0, -0.061, 0) },
			Cylinder = { at = v(0.135, -0.061, 0), stroke = 0.5, pivot = v(0, -0.061, 0) },
			EjectorRod = { at = v(0.359, -0.061, 0), stroke = 0.5, pivot = v(0, -0.061, 0) },
			Crane = { at = v(0.33, -0.157, 0), stroke = 0.5, pivot = v(0.351, -0.175, 0) },
		},
	},
	DDM4V7 = {
		butt = v(-1.203, -0.25, 0),
		eye = 1.13,
		over = 0.016,
		mag = {
			axis = v(0.059, -0.998, 0),
			grab = v(0.924, -1.23, 0),
			size = v(0.548, 1.294, 0.169),
			top = v(0.819, -0.285, 0),
			front = v(1.024, -0.35, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.052, 0.062, -0.015), stroke = 0.487, pivot = v(0, 0.065, 0) },
			Bolt = { at = v(0.611, 0, 0.006), stroke = 0.52, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.617, -0.15, -0.096), stroke = 0.5, pivot = v(0.572, -0.143, -0.091) },
		},
	},
	DesertEagle = {
		butt = v(-0.073, -0.361, 0),
		eye = 0.49,
		over = 0.020,
		mag = {
			axis = v(-0.292, -0.956, 0),
			grab = v(0.038, -0.803, 0),
			size = v(0.455, 0.828, 0.13),
			top = v(0.231, -0.199, -0),
			front = v(0.334, -0.24, 0),
		},
		parts = {
			Bolt = { at = v(0.416, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			SlideStop = { at = v(0.533, -0.097, -0.092), stroke = 0.5, pivot = v(0.442, -0.098, -0.091) },
			Slide = { at = v(0.146, 0.163, 0), stroke = 0.195, pivot = v(0, 0, 0) },
		},
	},
	DragunovSVD = {
		butt = v(-2.249, -0.39, 0),
		eye = 0.72,
		stock = 0.66,
		mag = {
			axis = v(0.032, -0.999, 0),
			grab = v(1.315, -0.955, 0),
			size = v(0.549, 0.908, 0.199),
			top = v(1.261, -0.292, 0),
			front = v(1.502, -0.338, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	FAL = {
		butt = v(-1.887, -0.425, 0),
		eye = 0.49,
		over = 0.104,
		mag = {
			axis = v(0.008, -1, 0),
			grab = v(1.229, -1.115, 0),
			size = v(0.471, 1.164, 0.192),
			top = v(1.203, -0.266, 0),
			front = v(1.411, -0.324, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.664, 0.013, -0.203), stroke = 0.715, pivot = v(1.664, 0.013, -0.143) },
			Bolt = { at = v(0.91, 0.006, -0.001), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	FAMAS = {
		butt = v(0.036, -0.284, 0),
		eye = 0.35,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.93, -0.863, 0),
			size = v(0.436, 0.877, 0.163),
			top = v(0.93, -0.223, 0),
			front = v(1.131, -0.266, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.145, 0.218, 0), stroke = 0.715, pivot = v(2.145, 0.195, 0) },
			Bolt = { at = v(1.04, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	FNMAG = {
		butt = v(-2.042, -0.44, 0),
		eye = 0.76,
		over = 0.132,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.242, -1.004, -0.423),
			size = v(0.845, 0.845, 0.592),
			top = v(1.242, -0.387, -0.423),
			front = v(1.664, -0.429, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.129, -0.032, 0.29), stroke = 0.91, pivot = v(2.129, -0.033, 0.234) },
			Bolt = { at = v(1.365, -0.058, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			FeedCover = { at = v(0.174, 0.364, 0), stroke = 0.5, pivot = v(2.184, 0.195, 0) },
			Belt = { at = v(1.266, -0.177, -0.116), stroke = 0.5, pivot = v(1.242, -0.065, -0.195) },
		},
	},
	FiveseveN = {
		butt = v(-0.045, -0.341, 0),
		eye = 0.38,
		mag = {
			axis = v(-0.358, -0.934, 0),
			grab = v(0.048, -0.732, 0),
			size = v(0.494, 0.752, 0.159),
			top = v(0.258, -0.183, 0),
			front = v(0.376, -0.22, 0),
		},
		parts = {
			SlideStop = { at = v(0.533, -0.097, -0.079), stroke = 0.5, pivot = v(0.468, -0.098, -0.077) },
			Slide = { at = v(0.27, 0.124, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.743, 0.032, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	G28 = {
		butt = v(-1.281, -0.209, 0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.925, -0.953, 0),
			size = v(0.518, 0.965, 0.192),
			top = v(0.917, -0.249, 0),
			front = v(1.158, -0.297, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.063, 0.069, -0.018), stroke = 0.487, pivot = v(0, 0.073, 0) },
			Bolt = { at = v(0.685, 0, 0.007), stroke = 0.52, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.691, -0.168, -0.107), stroke = 0.5, pivot = v(0.641, -0.16, -0.102) },
		},
	},
	G36C = {
		butt = v(-1.508, -0.285, 0),
		eye = 0.61,
		mag = {
			axis = v(0.064, -0.998, 0),
			grab = v(1.335, -1.284, 0),
			size = v(0.562, 1.356, 0.174),
			top = v(1.222, -0.294, 0),
			front = v(1.43, -0.362, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.605, 0.299, 0), stroke = 0.65, pivot = v(1.605, 0.24, 0) },
			Bolt = { at = v(0.877, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	G36K = {
		butt = v(-1.638, -0.286, 0),
		eye = 0.42,
		mag = {
			axis = v(0.064, -0.998, 0),
			grab = v(1.335, -1.284, 0),
			size = v(0.562, 1.356, 0.174),
			top = v(1.222, -0.294, 0),
			front = v(1.43, -0.362, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.664, 0.286, 0), stroke = 0.65, pivot = v(1.664, 0.24, 0) },
			Bolt = { at = v(0.877, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	G3A3 = {
		butt = v(-1.951, -0.336, 0),
		eye = 0.64,
		over = 0.048,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.229, -1.002, 0),
			size = v(0.461, 1.021, 0.189),
			top = v(1.229, -0.257, 0),
			front = v(1.443, -0.308, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.913, 0.065, -0.345), stroke = 0.65, pivot = v(2.795, 0.065, -0.091) },
			Bolt = { at = v(1.105, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	GalilACE22 = {
		butt = v(-1.562, -0.386, 0),
		eye = 1.30,
		stock = 1.22,
		over = 0.060,
		mag = {
			axis = v(0.064, -0.998, 0),
			grab = v(1.374, -1.348, 0),
			size = v(0.549, 1.354, 0.179),
			top = v(1.261, -0.359, 0),
			front = v(1.462, -0.427, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	Glock17 = {
		butt = v(-0.079, -0.4, 0),
		eye = 0.38,
		mag = {
			axis = v(-0.342, -0.94, 0),
			grab = v(0.026, -0.666, 0),
			size = v(0.417, 0.671, 0.162),
			top = v(0.211, -0.177, 0),
			front = v(0.306, -0.21, 0),
		},
		parts = {
			SlideStop = { at = v(0.49, -0.097, -0.081), stroke = 0.5, pivot = v(0.425, -0.098, -0.079) },
			Slide = { at = v(0.242, 0.124, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.671, 0.031, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	Glock18C = {
		butt = v(-0.079, -0.4, 0),
		eye = 0.41,
		mag = {
			axis = v(-0.342, -0.94, 0),
			grab = v(0.026, -0.666, 0),
			size = v(0.417, 0.671, 0.162),
			top = v(0.211, -0.177, 0),
			front = v(0.306, -0.21, 0),
		},
		parts = {
			SlideStop = { at = v(0.49, -0.097, -0.081), stroke = 0.5, pivot = v(0.425, -0.098, -0.079) },
			Slide = { at = v(0.242, 0.124, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.671, 0.031, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	Glock19 = {
		butt = v(-0.072, -0.264, 0),
		eye = 0.38,
		mag = {
			axis = v(-0.342, -0.94, 0),
			grab = v(0.038, -0.586, 0),
			size = v(0.384, 0.58, 0.162),
			top = v(0.19, -0.163, 0),
			front = v(0.287, -0.192, 0),
		},
		parts = {
			SlideStop = { at = v(0.464, -0.097, -0.081), stroke = 0.5, pivot = v(0.399, -0.098, -0.079) },
			Slide = { at = v(0.226, 0.124, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.632, 0.031, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	HK416 = {
		butt = v(-1.225, -0.238, 0),
		eye = 1.13,
		stock = 0.70,
		over = 0.016,
		mag = {
			axis = v(0.059, -0.998, 0),
			grab = v(0.924, -1.23, 0),
			size = v(0.548, 1.294, 0.169),
			top = v(0.819, -0.285, 0),
			front = v(1.024, -0.35, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.052, 0.062, -0.015), stroke = 0.487, pivot = v(0, 0.065, 0) },
			Bolt = { at = v(0.611, 0, 0.006), stroke = 0.52, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.617, -0.15, -0.096), stroke = 0.5, pivot = v(0.572, -0.143, -0.091) },
		},
	},
	HKMK23 = {
		butt = v(-0.077, -0.4, 0),
		eye = 0.43,
		mag = {
			axis = v(-0.309, -0.951, 0),
			grab = v(0.068, -0.751, 0),
			size = v(0.467, 0.754, 0.159),
			top = v(0.254, -0.201, 0),
			front = v(0.373, -0.239, 0),
		},
		parts = {
			SlideStop = { at = v(0.546, -0.097, -0.089), stroke = 0.5, pivot = v(0.481, -0.098, -0.087) },
			Slide = { at = v(0.319, 0.13, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.939, 0.031, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	HKUSP = {
		butt = v(-0.083, -0.368, 0),
		eye = 0.41,
		mag = {
			axis = v(-0.309, -0.951, 0),
			grab = v(0.047, -0.691, 0),
			size = v(0.432, 0.69, 0.159),
			top = v(0.218, -0.187, 0),
			front = v(0.329, -0.222, 0),
		},
		parts = {
			SlideStop = { at = v(0.494, -0.097, -0.084), stroke = 0.5, pivot = v(0.429, -0.098, -0.082) },
			Slide = { at = v(0.252, 0.124, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.697, 0.031, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	Kar98k = {
		butt = v(-2.525, -0.537, 0),
		eye = 2.54,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.748, -0.255, 0),
			size = v(0.585, 0.039, 0.13),
			top = v(0.748, -0.227, 0),
			front = v(1.04, -0.229, 0),
		},
		parts = {
			Bolt = { at = v(0.229, -0.082, 0.338), stroke = 0.643, pivot = v(0, 0, 0) },
		},
	},
	KrissVector = {
		butt = v(-1.021, -0.239, 0),
		eye = 1.02,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.703, -1.101, 0),
			size = v(0.319, 0.956, 0.163),
			top = v(1.703, -0.403, 0),
			front = v(1.846, -0.451, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.56, 0.039, -0.193), stroke = 0.52, pivot = v(1.56, 0.039, -0.156) },
			Bolt = { at = v(1.105, -0.073, 0.029), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	M110 = {
		butt = v(-1.898, -0.297, -0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.925, -0.953, 0),
			size = v(0.518, 0.965, 0.192),
			top = v(0.917, -0.249, 0),
			front = v(1.158, -0.297, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.063, 0.069, -0.018), stroke = 0.487, pivot = v(0, 0.073, 0) },
			Bolt = { at = v(0.685, 0, 0.007), stroke = 0.52, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.691, -0.168, -0.107), stroke = 0.5, pivot = v(0.641, -0.16, -0.102) },
		},
	},
	M14EBR = {
		butt = v(-1.854, -0.306, 0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.194, -0.977, -0),
			size = v(0.492, 1.007, 0.199),
			top = v(1.183, -0.242, 0),
			front = v(1.411, -0.292, 0),
		},
		parts = {
			OpRod = { at = v(0.819, 0.026, 0.189), stroke = 0.585, pivot = v(0.819, 0, 0.13) },
			Bolt = { at = v(0.618, 0.006, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	M16A4 = {
		butt = v(-1.68, -0.265, 0),
		eye = 0.85,
		over = 0.032,
		mag = {
			axis = v(0.059, -0.998, 0),
			grab = v(0.924, -1.23, 0),
			size = v(0.548, 1.294, 0.169),
			top = v(0.819, -0.285, 0),
			front = v(1.024, -0.35, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.052, 0.062, -0.015), stroke = 0.487, pivot = v(0, 0.065, 0) },
			Bolt = { at = v(0.611, 0, 0.006), stroke = 0.52, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.617, -0.15, -0.096), stroke = 0.5, pivot = v(0.572, -0.143, -0.091) },
		},
	},
	M1911A1 = {
		butt = v(-0.047, -0.345, 0),
		eye = 0.36,
		mag = {
			axis = v(-0.276, -0.961, 0),
			grab = v(0.077, -0.706, 0),
			size = v(0.402, 0.721, 0.138),
			top = v(0.237, -0.179, 0),
			front = v(0.335, -0.216, 0),
		},
		parts = {
			SlideStop = { at = v(0.52, -0.097, -0.073), stroke = 0.5, pivot = v(0.455, -0.098, -0.071) },
			Slide = { at = v(0.281, 0.104, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.772, 0.01, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	M200 = {
		butt = v(-2.588, -0.401, -0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.845, -0.768, 0),
			size = v(0.657, 0.754, 0.215),
			top = v(0.845, -0.217, 0),
			front = v(1.157, -0.255, 0),
		},
		parts = {
			Bolt = { at = v(0.292, -0.082, 0.339), stroke = 0.819, pivot = v(0, 0, 0) },
		},
	},
	M24 = {
		butt = v(-2.575, -0.557, 0),
		eye = 0.73,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.748, -0.289, 0),
			size = v(0.585, 0.033, 0.13),
			top = v(0.748, -0.265, 0),
			front = v(1.039, -0.267, 0),
		},
		parts = {
			Bolt = { at = v(0.234, -0.082, 0.339), stroke = 0.669, pivot = v(0, 0, 0) },
		},
	},
	M249 = {
		butt = v(-2.049, -0.435, 0),
		eye = 0.80,
		over = 0.132,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.202, -1.004, -0.423),
			size = v(0.845, 0.845, 0.592),
			top = v(1.202, -0.387, -0.423),
			front = v(1.625, -0.429, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.048, -0.032, 0.29), stroke = 0.91, pivot = v(2.047, -0.033, 0.234) },
			Bolt = { at = v(1.3, -0.058, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			FeedCover = { at = v(0.239, 0.364, 0), stroke = 0.5, pivot = v(2.08, 0.195, 0) },
			Belt = { at = v(1.227, -0.077, -0.116), stroke = 0.5, pivot = v(1.202, -0.065, -0.195) },
		},
	},
	M4A1 = {
		butt = v(-1.197, -0.25, 0),
		eye = 1.13,
		over = 0.028,
		mag = {
			axis = v(0.06, -0.998, 0),
			grab = v(0.924, -1.23, 0),
			size = v(0.548, 1.294, 0.169),
			top = v(0.819, -0.285, 0),
			front = v(1.023, -0.35, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.052, 0.062, -0.015), stroke = 0.487, pivot = v(0, 0.065, 0) },
			Bolt = { at = v(0.611, 0, 0.006), stroke = 0.52, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.617, -0.15, -0.096), stroke = 0.5, pivot = v(0.572, -0.143, -0.091) },
		},
	},
	M60E4 = {
		butt = v(-2.042, -0.44, -0),
		eye = 0.76,
		over = 0.136,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.131, -0.858, -0.375),
			size = v(0.78, 0.715, 0.514),
			top = v(1.131, -0.336, -0.375),
			front = v(1.521, -0.372, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.927, -0.032, 0.29), stroke = 0.91, pivot = v(1.927, -0.033, 0.234) },
			Bolt = { at = v(1.235, -0.058, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			FeedCover = { at = v(0.174, 0.364, 0), stroke = 0.5, pivot = v(1.976, 0.195, 0) },
			Belt = { at = v(1.188, -0.177, -0.116), stroke = 0.5, pivot = v(1.163, -0.065, -0.195) },
		},
	},
	M79 = {
		butt = v(-2.016, -0.57, 0),
		eye = 0.79,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.769, -0.104, 0),
			size = v(0.29, 0.273, 0.273),
			top = v(0.769, 0.096, 0),
			front = v(0.914, 0.082, 0),
		},
		parts = {
			Forend = { at = v(1.332, -0.325, 0), stroke = 0.5, pivot = v(0.624, -0.156, 0) },
			Barrel = { at = v(1.489, 0.045, 0), stroke = 0.5, pivot = v(0.624, -0.156, 0) },
		},
	},
	M98B = {
		butt = v(-2.589, -0.401, -0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.845, -0.71, 0),
			size = v(0.513, 0.689, 0.195),
			top = v(0.845, -0.207, 0),
			front = v(1.086, -0.242, 0),
		},
		parts = {
			Bolt = { at = v(0.269, -0.082, 0.339), stroke = 0.76, pivot = v(0, 0, 0) },
		},
	},
	MCXSpear = {
		butt = v(-1.626, -0.308, 0),
		eye = 0.73,
		over = 0.016,
		mag = {
			axis = v(0.001, -1, 0),
			grab = v(0.837, -1.002, -0),
			size = v(0.487, 1.035, 0.186),
			top = v(0.819, -0.246, 0),
			front = v(1.04, -0.298, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.052, 0.061, 0), stroke = 0.487, pivot = v(0, 0.065, 0) },
			SideCharger = { at = v(0.845, 0, -0.167), stroke = 0.78, pivot = v(0.845, 0, -0.117) },
			Bolt = { at = v(0.611, 0, 0.006), stroke = 0.52, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.617, -0.15, -0.096), stroke = 0.5, pivot = v(0.572, -0.143, -0.091) },
		},
	},
	MG4 = {
		butt = v(-1.821, -0.366, 0),
		eye = 0.76,
		over = 0.136,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.129, -0.858, -0.376),
			size = v(0.78, 0.715, 0.514),
			top = v(1.129, -0.336, -0.376),
			front = v(1.519, -0.372, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.927, -0.032, 0.29), stroke = 0.91, pivot = v(1.927, -0.033, 0.234) },
			Bolt = { at = v(1.235, -0.058, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			FeedCover = { at = v(0.174, 0.364, 0), stroke = 0.5, pivot = v(1.976, 0.195, 0) },
			Belt = { at = v(1.188, -0.177, -0.116), stroke = 0.5, pivot = v(1.163, -0.065, -0.195) },
		},
	},
	MGLM32 = {
		butt = v(-2.01, -0.222, 0),
		eye = 1.40,
		mag = {
			axis = v(-0.114, -0.993, 0),
			grab = v(0.315, -0.318, -0),
			size = v(0.644, 0.838, 0.761),
			top = v(0.315, 0.293, -0),
			front = v(0.634, 0.251, 0),
		},
		parts = {
			Cylinder = { at = v(0.462, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			Barrel = { at = v(2.015, 0.273, 0), stroke = 0.5, pivot = v(1.04, 0.286, 0) },
		},
	},
	MP5 = {
		butt = v(-1.537, -0.299, 0),
		eye = 0.57,
		over = 0.044,
		mag = {
			axis = v(0.141, -0.99, 0),
			grab = v(1.149, -1.254, 0),
			size = v(0.472, 1.322, 0.166),
			top = v(0.943, -0.289, 0),
			front = v(1.054, -0.355, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.057, 0.058, -0.309), stroke = 0.487, pivot = v(1.95, 0.059, -0.078) },
			Bolt = { at = v(0.832, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	MP5A3 = {
		butt = v(-1.508, -0.252, 0),
		eye = 0.57,
		over = 0.044,
		mag = {
			axis = v(0.141, -0.99, 0),
			grab = v(1.149, -1.254, 0),
			size = v(0.472, 1.322, 0.166),
			top = v(0.943, -0.289, 0),
			front = v(1.054, -0.355, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.057, 0.058, -0.309), stroke = 0.487, pivot = v(1.95, 0.059, -0.078) },
			Bolt = { at = v(0.832, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	MP5SD6 = {
		butt = v(-1.508, -0.252, 0),
		eye = 0.57,
		over = 0.044,
		mag = {
			axis = v(0.141, -0.99, 0),
			grab = v(1.149, -1.254, 0),
			size = v(0.472, 1.322, 0.166),
			top = v(0.943, -0.289, 0),
			front = v(1.054, -0.355, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.057, 0.058, -0.309), stroke = 0.487, pivot = v(1.95, 0.059, -0.078) },
			Bolt = { at = v(0.832, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	MP7A1 = {
		butt = v(-0.771, -0.168, 0),
		eye = 0.60,
		mag = {
			axis = v(-0.139, -0.99, 0),
			grab = v(0.479, -0.974, 0),
			size = v(0.339, 0.973, 0.163),
			top = v(0.579, -0.264, 0),
			front = v(0.671, -0.312, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.032, 0.143, 0), stroke = 0.39, pivot = v(0, 0.117, 0) },
		},
	},
	MakarovPM = {
		butt = v(-0.047, -0.276, 0),
		eye = 0.37,
		mag = {
			axis = v(-0.208, -0.978, 0),
			grab = v(0.084, -0.547, 0),
			size = v(0.283, 0.536, 0.125),
			top = v(0.175, -0.156, 0),
			front = v(0.256, -0.183, 0),
		},
		parts = {
			SlideStop = { at = v(0.39, -0.097, -0.071), stroke = 0.5, pivot = v(0.325, -0.098, -0.069) },
			Slide = { at = v(0.209, 0.091, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.59, 0.015, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	MatebaUnica = {
		butt = v(-0.364, -0.549, 0),
		eye = 0.38,
		parts = {
			Rounds = { at = v(0.099, 0.057, 0), stroke = 0.5, pivot = v(0, 0.057, 0) },
			Cylinder = { at = v(0.132, 0.057, 0), stroke = 0.5, pivot = v(0, 0.057, 0) },
			EjectorRod = { at = v(0.291, 0.057, 0), stroke = 0.5, pivot = v(0, 0.057, 0) },
			Crane = { at = v(0.304, 0.057, 0), stroke = 0.5, pivot = v(0.319, 0.057, 0) },
		},
	},
	Mossberg500 = {
		butt = v(-2.211, -0.563, 0),
		eye = 1.93,
		over = 0.012,
		parts = {
			Bolt = { at = v(0.877, -0.013, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			Pump = { at = v(2.232, -0.319, 0), stroke = 0.617, pivot = v(2.632, -0.163, 0) },
			Shell = { at = v(1.004, -0.302, 0), stroke = 0.5, pivot = v(0.975, -0.273, 0) },
		},
	},
	NTW20 = {
		butt = v(-1.998, -0.45, 0),
		eye = 0.82,
		stock = 0.97,
		over = 0.040,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.625, -0.103, -0.78),
			size = v(0.585, 0.221, 1.17),
			top = v(1.625, 0.058, -0.78),
			front = v(1.918, 0.047, 0),
		},
		parts = {
			Bolt = { at = v(0.715, 0.065, 0.566), stroke = 1.69, pivot = v(0, 0, 0) },
		},
	},
	NegevNG7 = {
		butt = v(-1.821, -0.366, 0),
		eye = 0.76,
		over = 0.136,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.132, -0.858, -0.376),
			size = v(0.78, 0.715, 0.514),
			top = v(1.132, -0.336, -0.376),
			front = v(1.522, -0.371, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.927, -0.032, 0.29), stroke = 0.91, pivot = v(1.927, -0.033, 0.234) },
			Bolt = { at = v(1.235, -0.058, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			FeedCover = { at = v(0.173, 0.364, 0), stroke = 0.5, pivot = v(1.976, 0.195, 0) },
			Belt = { at = v(1.188, -0.177, -0.116), stroke = 0.5, pivot = v(1.163, -0.065, -0.195) },
		},
	},
	P90 = {
		butt = v(0.053, -0.284, 0),
		eye = 0.69,
		over = 0.048,
		mag = {
			axis = v(0, -1, 0),
			grab = v(2.058, 0.105, 0),
			size = v(1.937, 0.221, 0.338),
			top = v(2.058, 0.266, 0),
			front = v(3.027, 0.255, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.886, 0, 0), stroke = 0.39, pivot = v(2.886, -0.033, 0) },
		},
	},
	PKM = {
		butt = v(-2.153, -0.471, 0),
		eye = 1.62,
		over = 0.168,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.202, -1.174, 0.423),
			size = v(0.845, 1.053, 0.65),
			top = v(1.202, -0.405, 0.423),
			front = v(1.625, -0.458, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.625, -0.13, 0.251), stroke = 1.04, pivot = v(1.625, -0.13, 0.195) },
			Bolt = { at = v(1.365, -0.084, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			FeedCover = { at = v(0.07, 0.195, 0), stroke = 0.5, pivot = v(1.625, 0.13, 0) },
			Belt = { at = v(1.203, -0.253, 0.138), stroke = 0.5, pivot = v(1.202, -0.13, 0.13) },
		},
	},
	PKP = {
		butt = v(-2.153, -0.471, 0),
		eye = 1.62,
		over = 0.172,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.202, -1.174, 0.423),
			size = v(0.845, 1.053, 0.65),
			top = v(1.202, -0.405, 0.423),
			front = v(1.625, -0.458, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.625, -0.13, 0.251), stroke = 1.04, pivot = v(1.625, -0.13, 0.195) },
			Bolt = { at = v(1.365, -0.084, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			FeedCover = { at = v(0.07, 0.195, 0), stroke = 0.5, pivot = v(1.625, 0.13, 0) },
			Belt = { at = v(1.203, -0.253, 0.138), stroke = 0.5, pivot = v(1.202, -0.13, 0.13) },
		},
	},
	PPSh41 = {
		butt = v(-2.031, -0.485, 0),
		eye = 1.11,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.767, -1.129, 0),
			size = v(0.858, 1.209, 0.364),
			top = v(0.637, -0.246, 0),
			front = v(0.754, -0.307, 0),
		},
		parts = {
			ChargingHandle = { at = v(0.715, 0, 0.167), stroke = 0.65, pivot = v(0.715, 0, 0.137) },
			Bolt = { at = v(0.618, 0, -0.001), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	PSG1 = {
		butt = v(-2.211, -0.368, 0),
		eye = 0.66,
		stock = 0.61,
		over = 0.040,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.229, -0.773, 0),
			size = v(0.461, 0.761, 0.189),
			top = v(1.229, -0.218, 0),
			front = v(1.443, -0.256, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.913, 0.065, -0.345), stroke = 0.65, pivot = v(2.795, 0.065, -0.091) },
			Bolt = { at = v(1.105, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	PTRD41 = {
		butt = v(-3.046, -0.195, 0),
		eye = 2.48,
		stock = 1.23,
		over = 0.124,
		parts = {
			Bolt = { at = v(0.975, 0, 0.618), stroke = 1.17, pivot = v(0, 0, 0) },
			Round = { at = v(0.962, 0.039, 0.195), stroke = 0.5, pivot = v(0.91, 0.039, 0.195) },
		},
	},
	QBZ95 = {
		butt = v(0.038, -0.287, 0),
		eye = 1.34,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.236, -1.238, 0),
			size = v(0.548, 1.304, 0.169),
			top = v(1.118, -0.287, 0),
			front = v(1.323, -0.352, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.47, 0.481, 0), stroke = 0.78, pivot = v(2.47, 0.429, 0) },
			Bolt = { at = v(1.138, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	RPD = {
		butt = v(-1.991, -0.487, 0),
		eye = 1.50,
		over = 0.036,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.04, -1.196, 0),
			size = v(1.105, 1.137, 0.494),
			top = v(1.04, -0.366, 0),
			front = v(1.461, -0.423, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.372, -0.156, 0.258), stroke = 0.91, pivot = v(1.371, -0.156, 0.189) },
			Bolt = { at = v(1.105, -0.078, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			FeedCover = { at = v(1.489, 0.208, 0), stroke = 0.5, pivot = v(0.39, 0.156, 0) },
			Belt = { at = v(1.159, -0.163, -0.016), stroke = 0.5, pivot = v(1.073, -0.195, 0) },
		},
	},
	RPG7V2 = {
		butt = v(0.093, -0.007, -0.011),
		eye = 3.34,
		mag = {
			axis = v(-0.974, -0.225, 0),
			grab = v(6.92, -0.227, 0),
			size = v(3.978, 0.598, 0.598),
			top = v(6.935, 0.209, 0),
			front = v(7.449, 0.179, 0),
		},
	},
	RPK = {
		butt = v(-1.672, -0.498, 0),
		eye = 1.30,
		over = 0.036,
		mag = {
			axis = v(0.206, -0.979, 0),
			grab = v(1.714, -1.91, 0),
			size = v(0.884, 1.994, 0.192),
			top = v(1.263, -0.455, 0),
			front = v(1.464, -0.555, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	Remington870 = {
		butt = v(-2.225, -0.567, 0),
		eye = 1.97,
		parts = {
			Bolt = { at = v(0.884, -0.013, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			Pump = { at = v(2.232, -0.319, 0), stroke = 0.617, pivot = v(2.6, -0.163, 0) },
			Shell = { at = v(1.004, -0.302, 0), stroke = 0.5, pivot = v(0.975, -0.273, 0) },
		},
	},
	Remington870MCS = {
		butt = v(-1.151, -0.25, 0),
		eye = 1.08,
		stock = 0.76,
		over = 0.024,
		parts = {
			Bolt = { at = v(0.877, -0.013, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			Pump = { at = v(2.1, -0.338, 0), stroke = 0.617, pivot = v(2.405, -0.163, 0) },
			Shell = { at = v(1.004, -0.302, 0), stroke = 0.5, pivot = v(0.975, -0.273, 0) },
		},
	},
	SCAR_H = {
		butt = v(-1.465, -0.319, 0),
		eye = 0.50,
		over = 0.016,
		mag = {
			axis = v(0.013, -1, 0),
			grab = v(1.17, -1.065, -0),
			size = v(0.554, 1.106, 0.199),
			top = v(1.138, -0.257, 0),
			front = v(1.385, -0.312, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.534, 0.026, -0.216), stroke = 0.91, pivot = v(1.534, 0.026, -0.13) },
			Bolt = { at = v(0.748, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.812, -0.195, -0.112), stroke = 0.5, pivot = v(0.812, -0.195, -0.111) },
		},
	},
	SCAR_L = {
		butt = v(-1.465, -0.319, 0),
		eye = 0.50,
		over = 0.016,
		mag = {
			axis = v(0.061, -0.998, 0),
			grab = v(1.256, -1.238, 0),
			size = v(0.548, 1.304, 0.169),
			top = v(1.138, -0.287, 0),
			front = v(1.343, -0.352, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.534, 0.026, -0.216), stroke = 0.91, pivot = v(1.534, 0.026, -0.13) },
			Bolt = { at = v(0.748, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.865, -0.195, -0.112), stroke = 0.5, pivot = v(0.865, -0.195, -0.111) },
		},
	},
	SIGM17 = {
		butt = v(-0.062, -0.322, 0),
		eye = 0.39,
		mag = {
			axis = v(-0.309, -0.951, 0),
			grab = v(0.062, -0.689, 0),
			size = v(0.429, 0.701, 0.159),
			top = v(0.236, -0.177, 0),
			front = v(0.343, -0.212, 0),
		},
		parts = {
			SlideStop = { at = v(0.507, -0.097, -0.08), stroke = 0.5, pivot = v(0.442, -0.098, -0.079) },
			Slide = { at = v(0.264, 0.124, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.726, 0.031, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	SIGMPX = {
		butt = v(-1.408, -0.315, 0),
		eye = 0.85,
		over = 0.016,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.84, -1.228, -0),
			size = v(0.429, 1.292, 0.166),
			top = v(0.819, -0.285, 0),
			front = v(1.008, -0.349, 0),
		},
		parts = {
			ChargingHandle = { at = v(-0.052, 0.062, -0.016), stroke = 0.487, pivot = v(0, 0.065, 0) },
			Bolt = { at = v(0.611, 0, 0.006), stroke = 0.52, pivot = v(0, 0, 0) },
			BoltCatch = { at = v(0.617, -0.15, -0.096), stroke = 0.5, pivot = v(0.572, -0.143, -0.091) },
		},
	},
	SIGP226 = {
		butt = v(-0.054, -0.322, 0),
		eye = 0.38,
		mag = {
			axis = v(-0.292, -0.956, 0),
			grab = v(0.066, -0.687, 0),
			size = v(0.412, 0.689, 0.125),
			top = v(0.228, -0.184, 0),
			front = v(0.333, -0.219, 0),
		},
		parts = {
			SlideStop = { at = v(0.494, -0.097, -0.079), stroke = 0.5, pivot = v(0.429, -0.098, -0.077) },
			Slide = { at = v(0.255, 0.124, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.704, 0.031, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	SPAS12 = {
		butt = v(-1.651, -0.306, 0),
		eye = 0.55,
		over = 0.020,
		parts = {
			Bolt = { at = v(0.916, -0.013, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			Pump = { at = v(2.697, -0.351, 0), stroke = 0.617, pivot = v(2.697, -0.208, 0) },
			Shell = { at = v(1.005, -0.341, -0), stroke = 0.5, pivot = v(0.975, -0.312, 0) },
		},
	},
	SW44Magnum = {
		butt = v(-0.332, -0.551, 0),
		eye = 0.54,
		over = 0.008,
		parts = {
			Rounds = { at = v(0.122, -0.068, 0), stroke = 0.5, pivot = v(0, -0.068, 0) },
			Cylinder = { at = v(0.138, -0.068, 0), stroke = 0.5, pivot = v(0, -0.068, 0) },
			EjectorRod = { at = v(0.362, -0.068, 0), stroke = 0.5, pivot = v(0, -0.068, 0) },
			Crane = { at = v(0.336, -0.171, 0), stroke = 0.5, pivot = v(0.357, -0.195, 0) },
		},
	},
	Saiga12 = {
		butt = v(-1.667, -0.472, 0),
		eye = 1.30,
		over = 0.036,
		mag = {
			axis = v(0.046, -0.999, 0),
			grab = v(1.367, -1.38, 0),
			size = v(0.645, 1.391, 0.218),
			top = v(1.261, -0.365, 0),
			front = v(1.521, -0.434, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	ScorpionEVO3 = {
		butt = v(-1.627, -0.301, -0),
		eye = 0.54,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.105, -1.282, 0),
			size = v(0.395, 1.338, 0.166),
			top = v(1.034, -0.305, 0),
			front = v(1.177, -0.372, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.43, 0.039, -0.205), stroke = 0.65, pivot = v(1.43, 0.039, -0.163) },
		},
	},
	SteyrAUG = {
		butt = v(0.074, -0.293, 0),
		eye = 0.31,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.429, -1.296, 0),
			size = v(0.514, 1.369, 0.173),
			top = v(1.365, -0.296, 0),
			front = v(1.573, -0.365, 0),
		},
		parts = {
			ChargingHandle = { at = v(3.114, 0.039, -0.212), stroke = 0.975, pivot = v(3.114, 0.039, -0.163) },
			Bolt = { at = v(1.202, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	TAC50 = {
		butt = v(-2.576, -0.427, 0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.845, -0.71, 0),
			size = v(0.657, 0.689, 0.228),
			top = v(0.845, -0.207, 0),
			front = v(1.157, -0.242, 0),
		},
		parts = {
			Bolt = { at = v(0.293, -0.082, 0.339), stroke = 0.819, pivot = v(0, 0, 0) },
		},
	},
	TAR21 = {
		butt = v(0.036, -0.281, 0),
		eye = 1.65,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.288, -1.238, 0),
			size = v(0.548, 1.304, 0.169),
			top = v(1.17, -0.287, 0),
			front = v(1.375, -0.352, 0),
		},
		parts = {
			ChargingHandle = { at = v(3.055, 0.026, -0.214), stroke = 0.78, pivot = v(3.055, 0.026, 0) },
			Bolt = { at = v(1.203, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	TRG42 = {
		butt = v(-2.588, -0.401, -0),
		eye = 0.00,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.845, -0.687, 0),
			size = v(0.513, 0.663, 0.195),
			top = v(0.845, -0.203, 0),
			front = v(1.086, -0.237, 0),
		},
		parts = {
			Bolt = { at = v(0.257, -0.082, 0.339), stroke = 0.728, pivot = v(0, 0, 0) },
		},
	},
	TT33 = {
		butt = v(-0.047, -0.338, 0),
		eye = 0.33,
		mag = {
			axis = v(-0.174, -0.985, 0),
			grab = v(0.157, -0.67, 0),
			size = v(0.301, 0.681, 0.125),
			top = v(0.244, -0.173, 0),
			front = v(0.328, -0.207, 0),
		},
		parts = {
			SlideStop = { at = v(0.442, -0.097, -0.068), stroke = 0.5, pivot = v(0.377, -0.098, -0.066) },
			Slide = { at = v(0.255, 0.091, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.707, 0.004, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	ThompsonM1A1 = {
		butt = v(-2.121, -0.443, 0),
		eye = 0.64,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.222, -1.329, 0),
			size = v(0.332, 1.332, 0.163),
			top = v(1.222, -0.356, 0),
			front = v(1.372, -0.423, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.235, 0.026, 0.193), stroke = 0.65, pivot = v(1.235, 0.026, 0.156) },
			Bolt = { at = v(0.812, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			Forend = { at = v(2.178, -0.325, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	UMP45 = {
		butt = v(-1.757, -0.321, 0),
		eye = 0.61,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.321, -1.325, 0),
			size = v(0.455, 1.358, 0.199),
			top = v(1.3, -0.334, 0),
			front = v(1.502, -0.402, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.145, 0.117, -0.23), stroke = 0.78, pivot = v(2.145, 0.117, -0.182) },
		},
	},
	Uzi = {
		butt = v(-1.59, -0.312, 0),
		eye = 0.60,
		mag = {
			axis = v(-0.07, -0.998, 0),
			grab = v(0.792, -1.256, 0),
			size = v(0.363, 1.289, 0.156),
			top = v(0.858, -0.315, 0),
			front = v(0.984, -0.379, 0),
		},
		parts = {
			ChargingHandle = { at = v(1.3, 0.234, 0), stroke = 0.715, pivot = v(1.3, 0.195, 0) },
			Bolt = { at = v(0.78, 0.007, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	VSS = {
		butt = v(-2.011, -0.391, 0),
		eye = 0.71,
		over = 0.004,
		mag = {
			axis = v(0.016, -1, 0),
			grab = v(1.306, -0.908, 0),
			size = v(0.513, 0.855, 0.199),
			top = v(1.261, -0.284, 0),
			front = v(1.488, -0.327, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	Vepr12 = {
		butt = v(-1.667, -0.472, 0),
		eye = 1.30,
		over = 0.060,
		mag = {
			axis = v(0, -1, 0),
			grab = v(1.391, -1.386, 0),
			size = v(1.235, 1.398, 0.39),
			top = v(1.314, -0.366, 0),
			front = v(1.752, -0.436, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	Vityaz = {
		butt = v(-1.535, -0.415, 0),
		eye = 1.30,
		over = 0.036,
		mag = {
			axis = v(0.011, -1, 0),
			grab = v(1.302, -1.349, 0),
			size = v(0.361, 1.355, 0.179),
			top = v(1.261, -0.359, 0),
			front = v(1.404, -0.427, 0),
		},
		parts = {
			BoltCarrier = { at = v(1.144, 0.039, 0.212), stroke = 0.65, pivot = v(0, 0, 0) },
		},
	},
	WaltherPDP = {
		butt = v(-0.102, -0.595, 0),
		eye = 0.39,
		mag = {
			axis = v(-0.342, -0.94, 0),
			grab = v(0.034, -0.67, 0),
			size = v(0.448, 0.685, 0.159),
			top = v(0.216, -0.17, 0),
			front = v(0.328, -0.204, 0),
		},
		parts = {
			SlideStop = { at = v(0.494, -0.097, -0.082), stroke = 0.5, pivot = v(0.429, -0.098, -0.081) },
			Slide = { at = v(0.247, 0.124, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.684, 0.031, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	WaltherPPK = {
		butt = v(-0.023, -0.257, 0),
		eye = 0.37,
		mag = {
			axis = v(-0.242, -0.97, 0),
			grab = v(0.07, -0.559, 0),
			size = v(0.295, 0.551, 0.125),
			top = v(0.179, -0.157, 0),
			front = v(0.255, -0.184, 0),
		},
		parts = {
			SlideStop = { at = v(0.39, -0.097, -0.071), stroke = 0.5, pivot = v(0.325, -0.098, -0.069) },
			Slide = { at = v(0.202, 0.084, 0), stroke = 0.156, pivot = v(0, 0, 0) },
			Barrel = { at = v(0.57, 0.012, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
	Win1897 = {
		butt = v(-2.211, -0.564, 0),
		eye = 1.97,
		over = 0.008,
		parts = {
			Bolt = { at = v(0.87, 0.039, 0), stroke = 0.5, pivot = v(0, 0, 0) },
			Pump = { at = v(2.133, -0.299, 0), stroke = 0.617, pivot = v(2.502, -0.163, 0) },
			Shell = { at = v(1.004, -0.302, 0), stroke = 0.5, pivot = v(0.975, -0.273, 0) },
		},
	},
	Win70 = {
		butt = v(-2.576, -0.557, 0),
		eye = 0.80,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.748, -0.294, 0),
			size = v(0.585, 0.039, 0.13),
			top = v(0.748, -0.266, 0),
			front = v(1.04, -0.268, 0),
		},
		parts = {
			Bolt = { at = v(0.234, -0.082, 0.339), stroke = 0.669, pivot = v(0, 0, 0) },
		},
	},
	X95SMG = {
		butt = v(0.038, -0.29, 0),
		eye = 1.47,
		mag = {
			axis = v(0, -1, 0),
			grab = v(0.962, -1.098, 0),
			size = v(0.253, 1.144, 0.156),
			top = v(0.962, -0.263, 0),
			front = v(1.072, -0.32, 0),
		},
		parts = {
			ChargingHandle = { at = v(2.47, 0.026, -0.214), stroke = 0.78, pivot = v(2.47, 0.026, 0) },
			Bolt = { at = v(1.203, 0, 0), stroke = 0.5, pivot = v(0, 0, 0) },
		},
	},
}
