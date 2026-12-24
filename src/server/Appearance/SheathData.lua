--[[
	SheathData (ModuleScript, server only)

	Where each sheath goes on the body (see Sheaths). They are made around their weapon, in its own
	axes: a weapon and its sheath always share the same place. Made with the models; not by hand.

	[weapon] = { body = its sheath, pack? = the one for a heavy pack }, and each one has:
		model     its name in ReplicatedStorage.MeleeSheaths
		mount     a name of Sheaths.SITES
		inward    of the model: what looks to the body, or to the pack
		up        of the model: what looks up
		anchor    of the model, in studs: what goes in that place of the body
		folded    the weapon is not seen in it as it is in the hands: the sheath has it, folded
		curved    it does not fit in the sheath for a knife that the clothes may have
]]

return {
	CombatKnife = {
		body = { model = "CombatKnifeSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0) },
	},
	SurvivalKnife = {
		body = { model = "SurvivalKnifeSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0) },
	},
	Karambit = {
		body = { model = "KarambitSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0), curved = true },
	},
	Dagger = {
		body = { model = "DaggerSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0) },
	},
	Switchblade = {
		body = { model = "SwitchbladeSheath", mount = "Belt", inward = Vector3.new(0, 0, -1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(-0.5011, 0, 0), folded = true },
	},
	ButterflyKnife = {
		body = { model = "ButterflyKnifeSheath", mount = "Belt", inward = Vector3.new(0, 0, -1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(-0.4862, 0, 0), folded = true },
	},
	KitchenKnife = {
		body = { model = "KitchenKnifeSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0) },
	},
	Cleaver = {
		body = { model = "CleaverSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0) },
	},
	HandBayonet = {
		body = { model = "HandBayonetSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0) },
	},
	TrenchKnife = {
		body = { model = "TrenchKnifeSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0) },
	},
	GlassShiv = {
		body = { model = "GlassShivSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0) },
	},
	Katana = {
		body = { model = "KatanaSheath", mount = "Hip", inward = Vector3.new(0, 0, 1), up = Vector3.new(-0.5592, -0.829, 0), anchor = Vector3.new(0, 0, 0) },
		pack = { model = "KatanaPackSheath", mount = "Pack", inward = Vector3.new(0, 0, 1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(1.495, 0.0072, 0) },
	},
	Wakizashi = {
		body = { model = "WakizashiSheath", mount = "Hip", inward = Vector3.new(0, 0, 1), up = Vector3.new(-0.6428, -0.766, 0), anchor = Vector3.new(0, 0, 0) },
		pack = { model = "WakizashiPackSheath", mount = "Pack", inward = Vector3.new(0, 0, 1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(1.1393, 0.0035, 0) },
	},
	Kukri = {
		body = { model = "KukriSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.848, 0.5299, 0), anchor = Vector3.new(0, 0, 0) },
		pack = { model = "KukriPackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(0.7989, -0.0923, 0) },
	},
	Saber = {
		body = { model = "SaberSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.5299, 0.848, 0), anchor = Vector3.new(0, 0, 0) },
		pack = { model = "SaberPackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(1.495, 0.0147, 0) },
	},
	ShortSword = {
		body = { model = "ShortSwordSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7193, 0.6947, 0), anchor = Vector3.new(0, 0, 0) },
		pack = { model = "ShortSwordPackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(1.2562, 0, 0) },
	},
	SerratedMachete = {
		body = { model = "SerratedMacheteSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7431, 0.6691, 0), anchor = Vector3.new(0, 0, 0) },
		pack = { model = "SerratedMachetePackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(1.1753, 0.0021, 0) },
	},
	SawSword = {
		body = { model = "SawSwordSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.6428, 0.766, 0), anchor = Vector3.new(0, 0, 0) },
		pack = { model = "SawSwordPackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(1.495, -0.0326, 0) },
	},
	FireAxe = {
		body = { model = "FireAxeSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.8829, 0.4695, 0), anchor = Vector3.new(3.77, 0, 0) },
		pack = { model = "FireAxePackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(1, 0, 0), anchor = Vector3.new(3.77, 0, 0) },
	},
	FellingAxe = {
		body = { model = "FellingAxeSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.8829, 0.4695, 0), anchor = Vector3.new(3.445, 0, 0) },
		pack = { model = "FellingAxePackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(1, 0, 0), anchor = Vector3.new(3.445, 0, 0) },
	},
	TacticalAxe = {
		body = { model = "TacticalAxeSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.8829, 0.4695, 0), anchor = Vector3.new(1.04, 0, 0) },
		pack = { model = "TacticalAxePackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(1, 0, 0), anchor = Vector3.new(1.04, 0, 0) },
	},
	CampHatchet = {
		body = { model = "CampHatchetSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.8829, 0.4695, 0), anchor = Vector3.new(1.17, 0, 0) },
		pack = { model = "CampHatchetPackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(1, 0, 0), anchor = Vector3.new(1.17, 0, 0) },
	},
	DoubleAxe = {
		body = { model = "DoubleAxeSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.8829, 0.4695, 0), anchor = Vector3.new(3.9, 0, 0) },
		pack = { model = "DoubleAxePackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(1, 0, 0), anchor = Vector3.new(3.9, 0, 0) },
	},
	SawbladeAxe = {
		body = { model = "SawbladeAxeSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.8829, 0.4695, 0), anchor = Vector3.new(2.99, 0, 0) },
		pack = { model = "SawbladeAxePackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(1, 0, 0), anchor = Vector3.new(2.99, 0, 0) },
	},
	WoodenBat = {
		body = { model = "WoodenBatSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.866, 0.5, 0), anchor = Vector3.new(4.16, 0, 0) },
	},
	AluminumBat = {
		body = { model = "AluminumBatSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.866, 0.5, 0), anchor = Vector3.new(4.186, 0, 0) },
	},
	NailBat = {
		body = { model = "NailBatSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.866, 0.5, 0), anchor = Vector3.new(4.4525, 0, 0) },
	},
	BarbedBat = {
		body = { model = "BarbedBatSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.866, 0.5, 0), anchor = Vector3.new(4.4525, 0, 0) },
	},
	PoliceBaton = {
		body = { model = "PoliceBatonSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.6947, 0.7193, 0), anchor = Vector3.new(1.339, 0, 0) },
	},
	TelescopicBaton = {
		body = { model = "TelescopicBatonSheath", mount = "Belt", inward = Vector3.new(0, 0, -1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(0.7787, 0, 0), folded = true },
	},
	StunBaton = {
		body = { model = "StunBatonSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.6947, 0.7193, 0), anchor = Vector3.new(1.625, 0, 0) },
	},
	SteelPipe = {
		body = { model = "SteelPipeSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.866, 0.5, 0), anchor = Vector3.new(2.145, 0, 0) },
	},
	BigWrench = {
		body = { model = "BigWrenchSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.7071, -0.7071, 0), anchor = Vector3.new(1.8525, 0, 0) },
	},
	ClawHammer = {
		body = { model = "ClawHammerSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.7071, -0.7071, 0), anchor = Vector3.new(1.534, 0, 0) },
	},
	Sledgehammer = {
		body = { model = "SledgehammerSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.8829, 0.4695, 0), anchor = Vector3.new(3.64, 0, 0) },
	},
	SpikedMace = {
		body = { model = "SpikedMaceSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.866, 0.5, 0), anchor = Vector3.new(2.99, 0, 0) },
	},
	GolfClub = {
		body = { model = "GolfClubSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.9135, 0.4067, 0), anchor = Vector3.new(1.495, 0, 0) },
	},
	CricketBat = {
		body = { model = "CricketBatSheath", mount = "Back", inward = Vector3.new(0, 1, 0), up = Vector3.new(-0.8829, 0, -0.4695), anchor = Vector3.new(3.9, 0, 0) },
	},
	FryingPan = {
		body = { model = "FryingPanSheath", mount = "Back", inward = Vector3.new(0, 1, 0), up = Vector3.new(-0.9511, 0, -0.309), anchor = Vector3.new(1.885, 0, 0) },
	},
	SteelKnuckles = {
		body = { model = "SteelKnucklesSheath", mount = "Belt", inward = Vector3.new(0, 0, -1), up = Vector3.new(-1, 0, 0), anchor = Vector3.new(-0.0663, 0, 0), folded = true },
	},
	FoldingShovel = {
		body = { model = "FoldingShovelSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.8988, 0.4384, 0), anchor = Vector3.new(1.3, 0, 0) },
	},
	Pickaxe = {
		body = { model = "PickaxeSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.9135, 0.4067, 0), anchor = Vector3.new(3.51, 0, 0) },
	},
	Sickle = {
		body = { model = "SickleSheath", mount = "Hip", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.7071, 0.7071, 0), anchor = Vector3.new(0, 0, 0) },
	},
	Scythe = {
		body = { model = "ScytheSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.9781, 0.2079, 0), anchor = Vector3.new(5.33, 0, 0) },
		pack = { model = "ScythePackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(1, 0, 0), anchor = Vector3.new(5.33, 0, 0) },
	},
	IceAxe = {
		body = { model = "IceAxeSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.8988, 0.4384, 0), anchor = Vector3.new(2.145, 0, 0) },
	},
	HalliganTool = {
		body = { model = "HalliganToolSheath", mount = "Back", inward = Vector3.new(0, 0, 1), up = Vector3.new(0.8988, 0.4384, 0), anchor = Vector3.new(2.6, 0, 0) },
	},
	Chainsaw = {
		body = { model = "ChainsawSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(-0.9397, 0.342, 0), anchor = Vector3.new(2.145, 0, 0) },
	},
	KnifeSpear = {
		body = { model = "KnifeSpearSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.9848, 0.1736, 0), anchor = Vector3.new(5.2, 0, 0) },
	},
	Trident = {
		body = { model = "TridentSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.9848, 0.1736, 0), anchor = Vector3.new(5.07, 0, 0) },
		pack = { model = "TridentPackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(1, 0, 0), anchor = Vector3.new(5.07, 0, 0) },
	},
	Halberd = {
		body = { model = "HalberdSheath", mount = "Back", inward = Vector3.new(0, 0, -1), up = Vector3.new(0.9848, 0.1736, 0), anchor = Vector3.new(5.33, 0, 0) },
		pack = { model = "HalberdPackSheath", mount = "Pack", inward = Vector3.new(0, 0, -1), up = Vector3.new(1, 0, 0), anchor = Vector3.new(5.33, 0, 0) },
	},
}
