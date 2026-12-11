-- Pandoc filter: link a book's chapters, exercises and answers.
--
-- Pandoc reads all the chapters as one document, so it numbers repeated
-- headings in order: exercises-3. This gives the ones worth linking to
-- an id that names its chapter: chapter-5, chapter-5-exercises,
-- chapter-5-answers, appendix-b. Then it adds the links:
--
--   "chapter 5", "chapters 4 and 5" and "Appendix B" to each one named
--   a chapter's exercises to its answers, and those answers back
--
-- A link inside the book that leads nowhere stops the build.

-- What can come between two numbers after "chapters".
local JOINS = { "–", "%-", ",?%sand%s", ",?%sor%s", "%sto%s", ",%s" }

local function closing_link(label, id)
  return pandoc.Para { pandoc.Link(label, "#" .. id) }
end

-- Name the headings, and end each set of exercises or answers with a
-- link to the other.
local function link_exercises(blocks)
  local out = pandoc.List()
  local number, in_chapter, in_answers, closing = 0, false, false, nil
  for _, block in ipairs(blocks) do
    if block.t == "Header" and block.level <= 2 then
      out:insert(closing)
      closing = nil
      local title = pandoc.utils.stringify(block)
      if block.level == 1 then
        local letter = title:match("^Appendix (%u)%f[%W]")
        in_chapter = not block.classes:includes("unnumbered")
        in_answers = letter and title:find("Answers")
        if in_chapter then
          number = number + 1
          block.identifier = "chapter-" .. number
        elseif letter then
          block.identifier = "appendix-" .. letter:lower()
        end
      elseif in_chapter and title == "Exercises" then
        local chapter = "chapter-" .. number
        block.identifier = chapter .. "-exercises"
        closing = closing_link("See the answers", chapter .. "-answers")
      elseif in_answers and title:find("^Chapter %d+$") then
        local chapter = "chapter-" .. title:match("%d+")
        block.identifier = chapter .. "-answers"
        closing = closing_link("Back to the exercises",
                               chapter .. "-exercises")
      end
    end
    out:insert(block)
  end
  out:insert(closing)
  return out
end

-- The first mention at or after `at`: its start, end, id, and whether
-- it's plural, so that more numbers may follow.
local function find_mention(text, at)
  local from, to, plural, number =
    text:find("%f[%a][Cc]hapter(s?)%s(%d+)", at)
  local a_from, a_to, letter = text:find("%f[%a]Appendix%s(%u)%f[%W]", at)
  if a_from and not (from and from < a_from) then
    return a_from, a_to, "appendix-" .. letter:lower(), false
  elseif from then
    return from, to, "chapter-" .. number, plural == "s"
  end
end

-- The next number in a list such as "chapters 4 and 5", if there is one.
local function find_joined(text, at)
  for _, join in ipairs(JOINS) do
    local _, to, number = text:find("^" .. join .. "(%d+)", at)
    if to then
      return to - #number + 1, to, "chapter-" .. number, true
    end
  end
end

local function to_inlines(text)
  local out = pandoc.List()
  for word, gap in text:gmatch("([^ \n]*)([ \n]?)") do
    if word ~= "" then out:insert(pandoc.Str(word)) end
    if gap == " " then out:insert(pandoc.Space()) end
    if gap == "\n" then out:insert(pandoc.SoftBreak()) end
  end
  return out
end

local function link_text(text)
  local out, at, plural = pandoc.List(), 1, false
  while true do
    local from, to, id
    if plural then from, to, id, plural = find_joined(text, at) end
    if not from then from, to, id, plural = find_mention(text, at) end
    if not from then break end
    out:extend(to_inlines(text:sub(at, from - 1)))
    out:insert(pandoc.Link(to_inlines(text:sub(from, to)), "#" .. id))
    at = to + 1
  end
  out:extend(to_inlines(text:sub(at)))
  return out
end

-- A mention spans several words, so join each run of them to search it.
local function link_mentions(inlines)
  local out, run = pandoc.List(), ""
  for _, inline in ipairs(inlines) do
    if inline.t == "Str" then
      run = run .. inline.text
    elseif inline.t == "Space" then
      run = run .. " "
    elseif inline.t == "SoftBreak" then
      run = run .. "\n"
    else
      out:extend(link_text(run))
      out:insert(inline)
      run = ""
    end
  end
  out:extend(link_text(run))
  return out
end

local function check_links(doc)
  local ids, missing = {}, pandoc.List()
  local function add(element) ids[element.identifier] = true end
  doc:walk { Header = add, Div = add, Span = add }
  doc:walk {
    Link = function(link)
      local id = link.target:match("^#(.*)")
      if id and not ids[id] then
        missing:insert(("%q links to #%s")
          :format(pandoc.utils.stringify(link), id))
      end
    end,
  }
  if #missing > 0 then
    error("nothing to link to:\n" .. table.concat(missing, "\n"), 0)
  end
end

function Pandoc(doc)
  doc.blocks = link_exercises(doc.blocks)
  local function leave(element) return element, false end
  doc = doc:walk {
    traverse = "topdown",
    Header = leave,
    Link = leave,
    Inlines = link_mentions,
  }
  check_links(doc)
  return doc
end
