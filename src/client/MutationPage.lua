local ReplicatedStorage = game:GetService("ReplicatedStorage")
local player = game:GetService("Players").LocalPlayer
local Ui = require(script.Parent:WaitForChild("UiKit"))
local Tree = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Mutations"))
local remote = ReplicatedStorage:WaitForChild("MutationChoice")
local Page = {}
Page.__index = Page
Page.HELP = {
	[Enum.PreferredInput.KeyboardAndMouse] = "Select one ability per stage. Select it again to confirm.",
	[Enum.PreferredInput.Gamepad] = "Choose an ability with the D-pad. Press A twice to confirm.",
	[Enum.PreferredInput.Touch] = "Tap an ability twice to confirm.",
}
local accents = { Ui.WARNING, Ui.GOLD, Ui.GREEN }

local function label(parent, text, x, y, width, height, color, size)
	local l = Ui.label(parent, text, size, Ui.FONT_TECH)
	l.Position = UDim2.fromScale(x, y)
	l.Size = UDim2.fromScale(width, height)
	l.TextColor3 = color
	l.TextWrapped = true
	return l
end

function Page.New(shell)
	local self = setmetatable({ cells = {}, links = {} }, Page)
	local panel = Ui.create("Frame", shell.canvas, { Name = "MutationTree", Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Ui.DARK, BackgroundTransparency = 0.06, BorderSizePixel = 0 })
	self.frame = panel
	Ui.outline(panel, Ui.LINE, 0.1, 1)
	label(panel, "MUTATION", 0.025, 0.015, 0.24, 0.1, Ui.TEXT, 24)
	self.status = label(panel, "", 0.265, 0.015, 0.71, 0.1, Ui.GOLD, 15)
	label(panel, "STAGE", 0.025, 0.125, 0.16, 0.075, Ui.TEXT_DIM, 13)
	for i, name in ipairs(Tree.Branches) do
		local head = label(panel, string.upper(name), 0.201 + (i-1)*0.26, 0.125, 0.252, 0.075, accents[i], 15)
		head.TextXAlignment = Enum.TextXAlignment.Center
	end
	for stage, name in ipairs(Tree.Stages) do
		local y = 0.208 + (stage-1)*0.132
		local row = { title = label(panel, ("0%d   %s"):format(stage, name), 0.025, y, 0.17, 0.114, Ui.TEXT, 14) }
		self.cells[stage] = row
		for branch, text in ipairs(Tree.Nodes[stage]) do
			local button = Ui.create("TextButton", panel, {
				Name = "Node" .. stage .. branch, Position = UDim2.fromScale(0.201 + (branch-1)*0.26, y),
				Size = UDim2.fromScale(0.252, 0.114), Text = text, TextWrapped = true,
				Font = Ui.FONT_BODY, TextSize = 15, BorderSizePixel = 0, AutoButtonColor = false,
			})
			row[branch] = { button = button, border = Ui.outline(button, Ui.LINE, 0, 1) }
			button.Activated:Connect(function()
				if not button.Selectable then return end
				if self.pending == button then
					self.pending = nil
					remote:FireServer(stage, branch)
				else
					self.pending = button
				end
				self:Refresh()
			end)
		end
	end
	label(panel, "Choose once per stage. Switch branches at the next stage. The clinic Antidote clears all mutation progress.", 0.025, 0.875, 0.95, 0.1, Ui.TEXT_DIM, 14)
	for _, attr in ipairs({ "MutationStage", "MutationPath", "MutationSeconds" }) do
		table.insert(self.links, player:GetAttributeChangedSignal(attr):Connect(function()
			if attr ~= "MutationSeconds" then self.pending = nil end
			self:Refresh()
		end))
	end
	table.insert(self.links, panel:GetPropertyChangedSignal("Visible"):Connect(function() self.pending = nil end))
	self:Refresh()
	return self
end

function Page:Refresh()
	local stage = player:GetAttribute("MutationStage") or 0
	local path = player:GetAttribute("MutationPath") or ""
	local left = math.max(0, Tree.Interval - (player:GetAttribute("MutationSeconds") or 0))
	self.first = nil
	if stage == 0 then
		self.status.Text = "HUMAN    /    Blood Moon bites carry a 1% mutation risk."
	elseif #path < stage then
		self.status.Text = "STAGE 0" .. stage .. "    /    Choose one ability. This locks the other two."
	elseif stage == #Tree.Stages then
		self.status.Text = "MUTANT    /    All five stages complete"
	else
		self.status.Text = ("STAGE 0%d    /    %02d:%02d outside safe zones until next stage"):format(stage, math.floor(left/60), left%60)
	end
	for i, row in ipairs(self.cells) do
		local open = i == stage and #path == i - 1
		row.title.TextColor3 = open and Ui.GOLD or i <= stage and Ui.TEXT or Ui.TEXT_DIM
		for b, cell in ipairs(row) do
			local button = cell.button
			local chosen = path:sub(i,i) == tostring(b)
			local active = chosen or (open and self.pending == button)
			button.Selectable, button.AutoButtonColor = open, open
			button.Text = (chosen and "ACTIVE   " or active and "CONFIRM   " or "") .. Tree.Nodes[i][b]
			button.BackgroundColor3 = active and accents[b] or open and Ui.GUNMETAL or Ui.PANEL
			button.TextColor3 = active and Ui.DARK or open and Ui.TEXT or Ui.TEXT_DIM
			cell.border.Color = (open or active) and accents[b] or Ui.LINE
			if open then self.first = self.first or button end
		end
	end
end

function Page:GetFirst() return self.first end

function Page:Destroy()
	for _, link in self.links do link:Disconnect() end
	self.frame:Destroy()
end

return Page
