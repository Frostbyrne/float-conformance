-- float-conformance harness: Lua tonumber() (parse only; Lua's default tostring is "%.14g").
-- Runs under PUC Lua 5.4 / 5.5 (string.pack) and LuaJIT 2.1 (ffi).  argv[1] = impl name.
local NAME = arg[1] or "lua"
local IMPL = arg[2] or NAME

local tobits64
if string.pack then
  tobits64 = function(x)
    local s = string.pack(">d", x)
    return "0x" .. (s:gsub(".", function(c) return string.format("%02x", c:byte()) end))
  end
else
  local ffi = require("ffi")
  local u = ffi.new("union { double d; uint8_t b[8]; }")
  tobits64 = function(x)
    u.d = x
    local t = {}
    for i = 7, 0, -1 do t[#t + 1] = string.format("%02x", u.b[i]) end  -- little-endian host
    return "0x" .. table.concat(t)
  end
end

-- minimal JSON decoder (requests only)
local function utf8enc(cp)
  if cp < 0x80 then return string.char(cp)
  elseif cp < 0x800 then return string.char(0xC0 + math.floor(cp / 64), 0x80 + cp % 64)
  elseif cp < 0x10000 then
    return string.char(0xE0 + math.floor(cp / 4096), 0x80 + math.floor(cp / 64) % 64, 0x80 + cp % 64)
  else
    return string.char(0xF0 + math.floor(cp / 262144), 0x80 + math.floor(cp / 4096) % 64,
                       0x80 + math.floor(cp / 64) % 64, 0x80 + cp % 64)
  end
end
local esc = { ['"'] = '"', ['\\'] = '\\', ['/'] = '/', b = '\b', f = '\f', n = '\n', r = '\r', t = '\t' }
local decode
local NULL = setmetatable({}, { __tostring = function() return "null" end })
local function skip(s, i) return (s:find("[^ \t\r\n]", i)) or (#s + 1) end
local function dstring(s, i) -- s[i] == '"'
  local out, j = {}, i + 1
  while true do
    local k = s:find('["\\]', j)
    if not k then error("unterminated string") end
    out[#out + 1] = s:sub(j, k - 1)
    if s:sub(k, k) == '"' then return table.concat(out), k + 1 end
    local c = s:sub(k + 1, k + 1)
    if c == "u" then
      local cp = tonumber(s:sub(k + 2, k + 5), 16); if not cp then error("bad \\u") end
      j = k + 6
      if cp >= 0xD800 and cp < 0xDC00 and s:sub(j, j + 1) == "\\u" then
        local lo = tonumber(s:sub(j + 2, j + 5), 16)
        if lo and lo >= 0xDC00 and lo < 0xE000 then
          cp = 0x10000 + (cp - 0xD800) * 1024 + (lo - 0xDC00); j = j + 6
        end
      end
      out[#out + 1] = utf8enc(cp)
    else
      if not esc[c] then error("bad escape") end
      out[#out + 1] = esc[c]; j = k + 2
    end
  end
end
decode = function(s, i)
  i = skip(s, i)
  local c = s:sub(i, i)
  if c == "{" then
    local t = {}; i = skip(s, i + 1)
    if s:sub(i, i) == "}" then return t, i + 1 end
    while true do
      i = skip(s, i)
      if s:sub(i, i) ~= '"' then error("expected key") end
      local k; k, i = dstring(s, i)
      i = skip(s, i); if s:sub(i, i) ~= ":" then error("expected :") end
      t[k], i = decode(s, i + 1)
      i = skip(s, i); local d = s:sub(i, i)
      if d == "}" then return t, i + 1 elseif d ~= "," then error("expected , or }") end
      i = i + 1
    end
  elseif c == "[" then
    local t = {}; i = skip(s, i + 1)
    if s:sub(i, i) == "]" then return t, i + 1 end
    while true do
      t[#t + 1], i = decode(s, i)
      i = skip(s, i); local d = s:sub(i, i)
      if d == "]" then return t, i + 1 elseif d ~= "," then error("expected , or ]") end
      i = i + 1
    end
  elseif c == '"' then return dstring(s, i)
  else
    local tok = s:match("^[%w%.%+%-]+", i); if not tok then error("bad value") end
    local v
    if tok == "true" then v = true elseif tok == "false" then v = false elseif tok == "null" then v = NULL
    else v = tonumber(tok) end
    return v, i + #tok
  end
end

local function jstr(s)
  return '"' .. s:gsub('[%c"\\\128-\255]', function(c) return string.format("\\u%04x", c:byte()) end) .. '"'
end

local VERSION = (jit and jit.version) or _VERSION
local out = io.stdout
for line in io.lines() do
  if line:find("%S") then
    local ok, req = pcall(decode, line, 1)
    if not ok or type(req) ~= "table" then
      out:write('{"error":', jstr("bad request: " .. tostring(req)), '}\n')
    elseif req.op == "info" then
      out:write('{"impl":', jstr(IMPL .. " (" .. VERSION .. " tonumber)"), ',"ops":["parse64"]}\n')
    elseif req.op == "parse64" then
      local r = {}
      for k, s in ipairs(req.s or {}) do
        local ok2, x = false, nil
        if type(s) == "string" then ok2, x = pcall(tonumber, s) end
        if not ok2 then r[k] = '"err:exception"'
        elseif x == nil then r[k] = '"err:tonumber returned nil"'
        else
          -- Lua 5.3+: decimal-integer strings yield the integer subtype; convert as Lua does (x + 0.0)
          if math.type and math.type(x) == "integer" then x = x + 0.0 end
          r[k] = '"' .. tobits64(x) .. '"'
        end
      end
      out:write('{"r":[', table.concat(r, ","), ']}\n')
    else
      out:write('{"error":"unsupported op"}\n')
    end
    out:flush()
  end
end
