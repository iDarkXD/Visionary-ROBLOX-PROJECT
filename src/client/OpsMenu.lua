local Data=require(script.Parent.OpsMenuData)
local Catalog=require(game.ReplicatedStorage.Shared.ItemCatalog)
local Icon=require(script.Parent.ItemIcon)
local p=game.Players.LocalPlayer
local rgb=Color3.fromRGB
local base,rail,plate,raised=rgb(15,22,25),rgb(22,31,34),rgb(30,41,44),rgb(42,55,58)
local ink,muted,gold,green,red=rgb(234,239,233),rgb(162,180,179),rgb(241,193,104),rgb(124,216,176),rgb(251,139,114)
local U=UDim2.new
local function node(parent,class,id,x,y,w,h,color)
	local o=Instance.new(class)
	o.Name=id
	o.BorderSizePixel=0
	o.Position=U(0,x,0,y)
	o.Size=U(w<=0 and 1 or 0,w,h<=0 and 1 or 0,h)
	o.BackgroundTransparency=color and 0 or 1
	if color then o.BackgroundColor3=color end
	o.Parent=parent
	return o
end
local function frame(parent,id,x,y,w,h,color)
	return node(parent,"Frame",id,x,y,w,h,color)
end
local function label(parent,id,str,x,y,w,h,color,size,class,bg)
	local o=node(parent,class or "TextLabel",id,x,y,w,h,bg)
	o.Text=str
	o.TextColor3=color or ink
	o.Font=Enum.Font.BuilderSansMedium
	o.TextSize=size or 15
	o.TextXAlignment=Enum.TextXAlignment.Left
	o.TextTruncate=Enum.TextTruncate.AtEnd
	return o
end
local function button(parent,id,str,x,y,w,h,color,bg,fn)
	local o=label(parent,id,str,x,y,w,h,color,14,"TextButton",bg)
	o.TextXAlignment=Enum.TextXAlignment.Center
	o.Font=Enum.Font.BuilderSansBold
	o.Activated:Connect(fn)
	return o
end
local function input(parent,id,value,hint,x,y,w,h)
	local o=label(parent,id,value,x,y,w,h,ink,15,"TextBox",raised)
	o.ClearTextOnFocus=false
	o.PlaceholderText=hint
	o.PlaceholderColor3=muted
	local pad=Instance.new("UIPadding")
	pad.PaddingLeft=UDim.new(0,9)
	pad.Parent=o
	return o
end
local function scroll(parent,id,x,y,w,h)
	local o=node(parent,"ScrollingFrame",id,x,y,w,h)
	o.CanvasSize=UDim2.new()
	o.ScrollBarThickness=4
	o.ScrollBarImageColor3=gold
	o.ScrollingDirection=Enum.ScrollingDirection.Y
	return o
end
local function right(o,x)
	o.Position=U(1,x,0,o.Position.Y.Offset)
	return o
end
local function bottom(o,y)
	o.Position=U(o.Position.X.Scale,o.Position.X.Offset,1,y)
	return o
end
local function mono(o)
	o.Font=Enum.Font.Code
	o.TextSize=13
	return o
end
local function wrap(o)
	o.TextTruncate=Enum.TextTruncate.None
	o.TextWrapped=true
	o.TextYAlignment=Enum.TextYAlignment.Top
	return o
end
local function clear(o)
	o:ClearAllChildren()
	o.CanvasPosition=Vector2.zero
end
local function remember(list,id)
	local i=table.find(list,id)
	if i then table.remove(list,i) end
	table.insert(list,1,id)
end

return function(gui,send,close,terminal,cancel)
	local root=frame(gui,"Menu",0,0,0,0,base)
	root.Visible=false
	root.AnchorPoint=Vector2.new(.5,.5)
	root.Position=UDim2.fromScale(.5,.5)
	root.Size=UDim2.fromScale(.95,.89)
	root.Active=true
	local limit=Instance.new("UISizeConstraint")
	limit.MaxSize=Vector2.new(990,570)
	limit.Parent=root
	local edge=Instance.new("UIStroke")
	edge.Color=raised
	edge.Parent=root
	local header=frame(root,"Header",0,0,0,54,rail)
	for i=0,2 do
		local stripe=frame(header,"Mark",19+i*7,17,4,20,gold)
		stripe.Rotation=16
	end
	local brand=label(header,"Brand","OPS",49,0,56,54,ink,23)
	brand.Font=Enum.Font.BuilderSansExtraBold
	local badge=mono(label(header,"Role","",110,0,-276,54,gold))
	right(button(header,"Terminal",">_  Console",0,9,102,36,ink,raised,terminal),-158)
	right(button(header,"Close","X",0,9,38,36,muted,plate,close),-46)
	local tabs=scroll(root,"Categories",0,55,175,-55)
	tabs.BackgroundTransparency=0
	tabs.BackgroundColor3=rail
	local browser=frame(root,"Actions",176,55,306,-55,base)
	local search=input(browser,"Search","","Find an action...",12,12,-24,38)
	local heading=mono(label(browser,"Heading","",14,52,-24,32,muted))
	local list=scroll(browser,"List",12,84,-20,-92)
	local detail=frame(root,"Detail",483,55,-483,-55,rail)
	local form=scroll(detail,"Form",15,12,-26,-79)
	local footer=frame(detail,"Footer",0,0,0,58,rail)
	bottom(footer,-58)
	local allowed,pins,recent,values={},{},{},{}
	local group,entry,mode,answer="Character",nil,"form",nil
	local small,compact,focused=false,false,false
	local category="All"
	local restorePicker
	local draw,nav,render,choose,picker,layout
	local waiting,deadline,request=false,0,0
	local function updateBadge()
		badge.Text=(p:GetAttribute("StaffRole") or ""):upper()..(p:GetAttribute("OpsDuty") and "   /   ON DUTY" or "")
	end
	p:GetAttributeChangedSignal("OpsDuty"):Connect(updateBadge)
	updateBadge()
	local function entries(section)
		local result={}
		if section=="Pinned" or section=="Recent" then
			for _,id in section=="Pinned" and pins or recent do
				if allowed[id] then table.insert(result,Data.byId[id]) end
			end
		else
			for _,g in Data.groups do
				if g.label==section or section=="All" then
					for _,e in g.entries do if allowed[e.id] then table.insert(result,e) end end
				end
			end
		end
		return result
	end
	local function abandon()
		if mode=="confirm" then cancel(request) end
		if mode=="confirm" or mode=="review" then mode="form" end
	end
	local function stepBack()
		abandon()
		mode="form"
		focused=false
		layout()
	end
	local function setGroup(name)
		if waiting then return end
		abandon()
		group=name
		search.Text=""
		list.CanvasPosition=Vector2.zero
		local first=entries(group)[1]
		if first then choose(first,false) else entry=nil focused=false mode="form" end
		layout()
	end
	nav=function()
		local saved=tabs.CanvasPosition
		tabs:ClearAllChildren()
		local pos=8
		local function tab(name,first)
			local count=#entries(name)
			if count==0 and not first then return end
			local active=name==group and search.Text==""
			local b=button(tabs,name,"   "..name,compact and pos or 8,compact and 4 or pos,compact and 122 or -16,compact and 36 or 38,active and gold or ink,active and raised or rail,function() setGroup(name) end)
			b.TextXAlignment=Enum.TextXAlignment.Left
			local n=right(mono(label(b,"Count",tostring(count),0,0,26,0,active and gold or muted)),-29)
			n.TextXAlignment=Enum.TextXAlignment.Center
			if active then frame(b,"Accent",0,0,3,0,gold) end
			pos+=compact and 124 or 40
		end
		tab("Pinned",true)
		tab("Recent",true)
		if not compact then
			frame(tabs,"Line",13,pos+5,-26,1,raised)
			pos+=14
		end
		for _,g in Data.groups do tab(g.label) end
		tabs.CanvasSize=compact and U(0,pos+6,0,0) or U(0,0,0,pos+8)
		tabs.CanvasPosition=saved
	end
	draw=function()
		local saved=list.CanvasPosition
		list:ClearAllChildren()
		local q=search.Text:lower()
		local y=0
		for _,e in entries(q=="" and group or "All") do
			if q~="" and not (e.title.." "..e.id.." "..e.group):lower():find(q,1,true) then continue end
			local active=e==entry
			local b=button(list,e.id,"",0,y,-6,49,ink,active and raised or rail,function() choose(e,true) end)
			label(b,"Name",e.title,12,3,-46,24,active and gold or ink,16)
			mono(label(b,"Code",e.id,12,25,-44,20,muted))
			right(label(b,"Arrow",table.find(pins,e.id) and utf8.char(9733) or ">",0,0,22,49,active and gold or muted,17),-27)
			y+=54
		end
		heading.Text=(q=="" and group or "Results"):upper().."   /   "..y/54
		if y==0 then
			wrap(label(list,"Empty",q~="" and "No matching actions." or group=="Pinned" and "Select an action and use Pin to keep it here." or "Your last actions will appear here.",4,10,-14,80,muted))
		end
		list.CanvasSize=U(0,0,0,y)
		list.CanvasPosition=saved
	end
	search:GetPropertyChangedSignal("Text"):Connect(function()
		list.CanvasPosition=Vector2.zero
		draw()
		nav()
	end)
	local function submit(line)
		if waiting or not line then return end
		waiting=true
		request+=1
		local key=request
		mode="waiting"
		render()
		send(line,key)
		task.delay(5,function()
			if waiting and key==request then
				waiting=false
				mode="result"
				answer="No response yet. Check the console before retrying."
				render()
			end
		end)
	end
	local function set(i,value)
		local offset=mode=="form" and form.CanvasPosition or Vector2.zero
		values[i]=value
		if i==1 then
			if entry.id=="item" or entry.id=="drop" then values[2]="max" values[3]="1" end
			if entry.id=="weather" then values[2]=Data.options(entry.fields[2],values)[1] end
			if entry.id=="mutation" then values[2]="Auto" end
			if entry.id=="catalog" then values[2]="1" end
		end
		mode="form"
		render()
		form.CanvasPosition=offset
	end
	picker=function(i,field)
		mode="picker"
		clear(form)
		footer:ClearAllChildren()
		form.CanvasSize=UDim2.new()
		form.AutomaticCanvasSize=Enum.AutomaticSize.None
		local short=root.AbsoluteSize.Y<435
		if short then
			local pos,size=detail.Position,detail.Size
			detail.Position=UDim2.new()
			detail.Size=UDim2.fromScale(1,1)
			header.Visible=false
			tabs.Visible=false
			browser.Visible=false
			restorePicker=function()
				header.Visible=true
				tabs.Visible=true
				browser.Visible=not small or not focused
				detail.Position=pos
				detail.Size=size
				restorePicker=nil
			end
		end
		local isItem=field.item
		button(form,"Cancel","<  Back",0,0,76,36,ink,raised,function() mode="form" render() end)
		label(form,"Prompt","Select "..field.label,90,0,-100,36,gold,17)
		local query=input(form,"Filter","","Filter...",short and 88 or 0,short and 0 or 46,short and -96 or -6,38)
		form.Prompt.Visible=not short
		local top=short and 46 or 94
		local sub
		if isItem then
			sub=scroll(form,"Types",0,top,-5,43)
			sub.ScrollingDirection=Enum.ScrollingDirection.X
			top+=51
		end
		local options=scroll(form,"Options",0,top,-5,-top)
		local function refresh()
			clear(options)
			local y=0
			if sub then
				sub:ClearAllChildren()
				for n,name in Data.categories do
					button(sub,name,name,(n-1)*105,0,100,34,category==name and base or ink,category==name and gold or raised,function() category=name refresh() end)
				end
				sub.CanvasSize=U(0,#Data.categories*105,0,0)
			end
			local q=query.Text:lower()
			for _,v in isItem and Data.items or Data.options(field,values) do
				local item=isItem and Catalog.ITEMS[v]
				if item and category~="All" and item.category~=category then continue end
				if not (v.." "..(item and item.name or "")):lower():find(q,1,true) then continue end
				local row=button(options,v,"",0,y,-6,item and 51 or 40,ink,values[i]==v and raised or plate,function() set(i,v) end)
				label(row,"Option",item and item.name or v,10,0,-18,item and 27 or 40,values[i]==v and gold or ink)
				if item then
					mono(label(row,"Meta",v.."  /  "..item.rarity..(Catalog.HasTiers(v) and "  /  T1-"..Catalog.MostTier(v) or ""),10,24,-18,22,muted))
				end
				y+=item and 55 or 44
			end
			if y==0 then label(options,"Empty","No matches available.",4,0,-8,38,muted) end
			options.CanvasSize=U(0,0,0,y)
		end
		query:GetPropertyChangedSignal("Text"):Connect(refresh)
		refresh()
		if field.player=="history" or field.player=="id" then
			local box=input(footer,"UserId","","Offline user ID",14,6,-120,40)
			right(button(footer,"Use","Use ID",0,6,78,40,base,gold,function() if box.Text:match("^%d+$") then set(i,box.Text) end end),-94)
		else
			button(footer,"Done","Cancel",15,6,-30,40,ink,raised,function() mode="form" render() end)
		end
	end
	render=function()
		if restorePicker then restorePicker() end
		clear(form)
		footer:ClearAllChildren()
		if not entry then
			label(form,"Welcome",next(allowed) and "Select an action" or "Loading permissions...",4,12,-12,36,gold,19)
			return
		end
		local id=entry.id
		local y=0
		local function action(title,fn,color)
			button(footer,"Run",title,15,6,-30,42,base,color or gold,fn)
		end
		local function again()
			abandon()
			mode="form"
			render()
		end
		if small then
			button(form,"Back","<  Actions",0,0,94,33,ink,raised,stepBack)
			y+=40
		end
		mono(label(form,"Tag",entry.group:upper().."   /   "..id:upper(),0,y,-86,24,gold))
		local pinned=table.find(pins,id)
		right(button(form,"Pin",pinned and "Unpin" or "+ Pin",0,y,72,33,pinned and gold or ink,raised,function()
			if pinned then table.remove(pins,pinned) else table.insert(pins,1,id) end
			nav() draw() render()
		end),-80)
		y+=28
		local title=label(form,"Title",entry.title,0,y,-18,34,ink,23)
		title.Font=Enum.Font.BuilderSansBold
		y+=40
		if mode~="form" then
			local confirm=mode=="confirm" or mode=="review"
			local msg=mode=="waiting" and "Waiting for server..." or mode=="review" and ("Review before applying\n\n"..entry.desc.."\n\n"..Data.line(id,values)) or answer or ""
			local body=wrap(label(form,"Response",msg,0,y,-14,40,confirm and red or ink,15))
			body.AutomaticSize=Enum.AutomaticSize.Y
			form.AutomaticCanvasSize=Enum.AutomaticSize.Y
			if confirm then
				button(footer,"Cancel","Cancel",15,6,90,42,ink,raised,again)
				button(footer,"Confirm","Confirm",114,6,-129,42,base,red,function()
					if mode=="confirm" and os.clock()>deadline then again() return end
					submit(mode=="confirm" and "confirm" or Data.line(id,values))
				end)
			elseif not waiting then action("Back to action",again) end
			return
		end
		form.AutomaticCanvasSize=Enum.AutomaticSize.None
		local desc=wrap(label(form,"Description",entry.desc,0,y,-14,48,muted,15))
		y+=51
		local function launch()
			local cmd=Data.line(id,values)
			if not cmd then return end
			if Data.danger[id] and not table.find({"clearinventory","kick","warn","suspend","revoke"},id) then
				mode="review"
				render()
			else submit(cmd) end
		end
		action("Apply",launch,Data.danger[id] and red or gold)
		local preview=mono(label(form,"Preview","",0,0,-10,26,green))
		local function sync()
			local cmd=Data.line(id,values)
			preview.Text=cmd and "> "..cmd or "Choose a valid value"
			footer.Run.Text=cmd and entry.title or "Selection required"
			footer.Run.Active=cmd~=nil
			footer.Run.BackgroundColor3=cmd and (Data.danger[id] and red or gold) or muted
		end
		for i,f in entry.fields do
			local v=values[i]
			local top=f.stack and (Catalog.ITEMS[values[1]].stack or 1) or f.max
			if f.stack and top==1 then continue end
			if f.tier and not Catalog.HasTiers(values[1]) then continue end
			mono(label(form,"Field"..i,f.label:upper(),0,y,-14,22,muted))
			y+=24
			if f.item then
				local item=Catalog.ITEMS[v]
				local b=button(form,"Value"..i,"",0,y,-8,68,ink,raised,function() picker(i,f) end)
				local icon=frame(b,"Preview",6,4,76,60,plate)
				local ok,previewIcon=pcall(Icon.NewWide,icon,v,76/60,{id=v})
				if not ok or not previewIcon then
					local fallback=mono(label(icon,"Initials",v:sub(1,3):upper(),0,0,0,0,gold))
					fallback.TextXAlignment=Enum.TextXAlignment.Center
				end
				label(b,"Item",item.name,92,7,-123,27,ink,16)
				mono(label(b,"Rarity",item.category.." / "..item.rarity,92,32,-123,25,gold))
				right(label(b,"Open",">",0,0,18,68,muted),-24)
				y+=76
			elseif f.min then
				local function round(n) return tostring(math.clamp(math.round(n*10)/10,f.min,top)) end
				local reset=id=="speed" or id=="damage"
				local box=input(form,"Value"..i,v,"",50,y,reset and -180 or -108,40)
				box.TextXAlignment=Enum.TextXAlignment.Center
				box:GetPropertyChangedSignal("Text"):Connect(function()
					local n=tonumber(box.Text)
					values[i]=n and n>=f.min and n<=top and (f.step<1 or n%1==0) and tostring(n) or ""
					sync()
				end)
				box.FocusLost:Connect(function()
					local n=tonumber(box.Text)
					if n and n==n and n>=f.min and n<=top then
						values[i]=tostring(f.step<1 and n or math.round(n))
						box.Text=values[i]
						if id=="mutation" then values[2]="Auto" task.defer(render) end
					end
					sync()
				end)
				local function inc(sign) set(i,round((tonumber(values[i]) or f.min)+sign*f.step)) end
				button(form,"Minus"..i,"-",0,y,44,40,gold,raised,function() inc(-1) end)
				right(button(form,"Plus"..i,"+",0,y,44,40,gold,raised,function() inc(1) end),reset and -124 or -52)
				if reset then right(button(form,"Reset","Reset",0,y,66,40,ink,raised,function() set(i,"reset") end),-74) end
				y+=49
			elseif f.typed then
				local box=input(form,"Value"..i,v,"Name",0,y,-8,40)
				box:GetPropertyChangedSignal("Text"):Connect(function() values[i]=box.Text sync() end)
				y+=49
			elseif f.path then
				local stage=tonumber(values[1]) or 1
				local auto=values[i]=="Auto"
				button(form,"Auto",auto and "Automatic" or "Use automatic",0,y,-8,35,auto and gold or ink,raised,function() set(i,"Auto") end)
				y+=40
				for k=1,stage-1 do
					label(form,"Stage","Stage "..k,0,y,88,36,ink)
					for n=1,3 do
						local selected=not auto and v:sub(k,k)==tostring(n)
						button(form,"Node"..k..n,tostring(n),88+(n-1)*50,y,46,36,selected and base or ink,selected and gold or raised,function()
							local path=auto and string.rep("1",stage-1) or v
							set(i,path:sub(1,k-1)..n..path:sub(k+1))
						end)
					end
					y+=41
				end
			else
				local opts=Data.options(f,values)
				if not f.player and #opts<=3 and #table.concat(opts)<24 then
					for n,opt in opts do
						local selected=v==opt
						local b=button(form,"Choice"..i.."_"..n,opt,0,y,1,39,selected and gold or ink,selected and raised or plate,function() set(i,opt) end)
						b.Position=U((n-1)/#opts,0,0,y)
						b.Size=U(1/#opts,-8,0,39)
						if selected then bottom(frame(b,"Active",0,0,0,2,gold),-2) end
					end
				else
					local b=button(form,"Value"..i,"    "..(v~="" and v or "Choose player..."),0,y,-8,40,ink,raised,function() picker(i,f) end)
					b.TextXAlignment=Enum.TextXAlignment.Left
					right(label(b,"Open",">",0,0,20,40,muted),-26)
				end
				y+=50
			end
		end
		preview.Position=UDim2.fromOffset(0,y)
		form.CanvasSize=U(0,0,0,y+31)
		sync()
	end
	choose=function(e,focus)
		if waiting then return end
		abandon()
		entry=e
		mode="form"
		values={}
		focused=focus
		for i,f in e.fields do
			values[i]=f.default or (f.player and f.player=="any" and p.Name) or ""
			if f.player=="camera" then values[i]="off" end
		end
		if focus then layout() end
	end
	layout=function()
		if restorePicker then restorePicker() end
		local w=root.AbsoluteSize.X
		compact=w<795
		small=w<590
		local top=compact and 104 or 55
		local left=compact and 0 or 175
		local middle=small and w or math.floor((w-left)*.41)
		tabs.ScrollingDirection=compact and Enum.ScrollingDirection.X or Enum.ScrollingDirection.Y
		tabs.Size=compact and U(1,0,0,46) or U(0,175,1,-55)
		browser.Position=U(0,left,0,top)
		browser.Size=U(0,middle,1,-top)
		browser.Visible=not small or not focused
		local start=small and 0 or left+middle
		detail.Position=U(0,start,0,top)
		detail.Size=U(1,-start,1,-top)
		detail.Visible=not small or focused
		if mode=="picker" then mode="form" end
		nav() draw() render()
	end
	root:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
	local menu={root=root}
	function menu.reset()
		request+=1
		allowed,pins,recent,values={},{},{},{}
		entry=nil
		waiting=false
		focused=false
		mode="form"
		search.Text=""
		updateBadge()
		layout()
	end
	function menu.load(usages)
		allowed=usages
		for _,g in Data.groups do
			if #entries(g.label)>0 then setGroup(g.label) break end
		end
	end
	function menu.dismiss()
		abandon()
	end
	function menu.receive(message,ticket,confirm)
		if not waiting or request~=ticket then
			if confirm then cancel(ticket) end
			return
		end
		waiting=false
		answer=message
		remember(recent,entry.id)
		if entry.id=="setpoint" and message:match("^Saved ") then remember(Data.points,values[1]) end
		if confirm and not root.Visible then
			cancel(ticket)
			mode="form"
		elseif confirm then
			answer=message:gsub("Type confirm.*","Confirm within 10 seconds.")
			mode="confirm"
			deadline=os.clock()+10
			local token=request
			task.delay(10,function()
				if request==token and mode=="confirm" then mode="result" answer="Confirmation expired." render() end
			end)
		else mode="result" end
		nav() draw() render()
	end
	function menu.open()
		root.Visible=true
		if mode=="confirm" or mode=="review" then mode="form" end
		layout()
	end
	return menu
end
