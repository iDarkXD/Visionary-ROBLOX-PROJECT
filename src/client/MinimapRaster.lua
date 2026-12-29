--!optimize 2
-- Sliding terrain tiles. No EditableImage permission or runtime terrain queries.
local Encoding=game:GetService("EncodingService")
local Raster={}
local TILE=16
local COUNT=game:GetService("UserInputService").TouchEnabled and 5 or 7
local VISIBLE=(COUNT-1)*TILE
-- Keep in sync with Plan.LANDS and MinimapSurvey's surface IDs.
local colors={"192326","CCAA75","526C51","366951","CBD8D8","91975F","998C48","B46948",
	"B69B57","789453","68584B","45695C","337E97","8FB7C6","8A8172","BA895C",
	"43484B","8E8875","D3B78A","584738","324936","9BBC45"}
local palette={}
for id,hex in colors do
	local c=Color3.fromHex(hex)
	for shade=0,10 do
		local gain=1+(shade-5)*.094
		local function byte(n) return math.clamp(math.round(n*255*gain),0,255) end
		palette[(id-1)*11+shade]=Color3.fromRGB(byte(c.R),byte(c.G),byte(c.B))
	end
end

local function decode(folder)
	local chunks={}
	for i=1,folder:GetAttribute("Chunks") do
		local chunk=folder:WaitForChild(tostring(i),12)
		if not chunk then return end
		chunks[i]=chunk.Value
	end
	local a=folder:GetAttributes()
	local encoded=buffer.fromstring(table.concat(chunks))
	a.pixels=Encoding:DecompressBuffer(Encoding:Base64Decode(encoded),Enum.CompressionAlgorithm.Zstd)
	assert(buffer.len(a.pixels)==a.Width*a.Height,"Incomplete map layer")
	return a
end

function Raster.load(lands,label)
	local atlas=lands:WaitForChild("MinimapAtlas",12)
	if not atlas then return end
	local world=decode(atlas:WaitForChild("World",12))
	local town=decode(atlas:WaitForChild("Town",12))
	if not world or not town or not label.Parent then return end
	local tiles={}
	local function sample(x,z)
		local layer=world
		if x>=town.X and x<town.X+town.Width*town.Step and z>=town.Z and z<town.Z+town.Height*town.Step then layer=town end
		local u=math.floor((x-layer.X)/layer.Step)
		local v=math.floor((z-layer.Z)/layer.Step)
		if u<0 or u>=layer.Width or v<0 or v>=layer.Height then return palette[0] end
		return palette[buffer.readu8(layer.pixels,v*layer.Width+u)]
	end
	-- Each tile contains sixteen one-pixel scanlines. Repaint only an entering
	-- row/column of tiles when the player crosses a boundary.
	local white=Color3.new(1,1,1)
	local function tile()
		local f=Instance.new("Frame")
		f.Size=UDim2.fromScale(1/COUNT,1/COUNT)
		f.BackgroundTransparency=1
		local rows={}
		for j=0,TILE-1 do
			local row=Instance.new("Frame")
			row.Size=UDim2.new(1,1,1/TILE,1)
			row.Position=UDim2.fromScale(0,j/TILE)
			row.BorderSizePixel=0
			row.BackgroundColor3=white
			local g=Instance.new("UIGradient")
			g.Parent=row
			rows[j]=g
			row.Parent=f
		end
		f.Parent=label
		return {frame=f,rows=rows}
	end
	local keys=table.create(TILE)
	local function update(t,x,z,step)
		for j=0,TILE-1 do
			local y=(z*TILE+j+.5)*step
			for i=0,TILE-1 do
				keys[i+1]=ColorSequenceKeypoint.new(i/(TILE-1),sample((x*TILE+i+.5)*step,y))
			end
			t.rows[j].Color=ColorSequence.new(keys)
		end
		t.x,t.z,t.step=x,z,step
	end
	label.Size=UDim2.fromScale(COUNT/(COUNT-1),COUNT/(COUNT-1))
	local prevX,prevZ,prevSpan
	return function(point,span)
		local step=span/VISIBLE
		local x0=math.floor(point.X/(TILE*step))-COUNT//2
		local z0=math.floor(point.Z/(TILE*step))-COUNT//2
		if x0~=prevX or z0~=prevZ or span~=prevSpan then
			for j=0,COUNT-1 do
				for i=0,COUNT-1 do
					local x,z=x0+i,z0+j
					local index=x%COUNT+(z%COUNT)*COUNT
					local t=tiles[index] or tile()
					tiles[index]=t
					if t.x~=x or t.z~=z or t.step~=step then update(t,x,z,step) end
					t.frame.Position=UDim2.fromScale(i/COUNT,j/COUNT)
				end
			end
			prevX,prevZ,prevSpan=x0,z0,span
			label.Visible=true
		end
		label.Position=UDim2.fromScale(.5+((x0+COUNT/2)*TILE*step-point.X)/span,.5+((z0+COUNT/2)*TILE*step-point.Z)/span)
	end
end
return Raster
