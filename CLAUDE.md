# How to make a video from chat
The user writes simple English / Pashto and gives only an idea. Claude does the rest.
1. `git pull` (the bots commit new assets).
2. Write the scene plan yourself as `stories/<name>.json` (format: the prompt() text in planner.py). ~40 s per part.
3. Missing place or object: use what exists, or add lines to `wanted.txt`, push, then pull the pictures GitHub downloaded.
4. `python planner.py stories/<name>.json story.json && python engine.py story.json video.mp4` (needs pillow, ffmpeg).
5. Send video.mp4, plus the lines from assets/CREDITS_vecteezy.txt for pictures used.
Story objects are in things.py (nest, eggs, food, net, gift); objects take from/until/wobble.
Moving animals/people/snakes are in creatures.py (used as actors). For a new one, add it there with moving parts; the user wants every living thing to move.
Speaking actions: talk, explain, point, shrug.
Use several actions at once ("fly+talk", "walk+peck"); blinking is automatic. Camera (user rule): narrator speaking = whole place; one character speaking = a bit closer, gliding straight to the next; several at once = still; while someone moves, keep everyone in view; a line can set "look" to show the character it talks about.
Narrator: lines with who "narrator" (tell the story, link scenes). "together":true = same time as the previous line. "snow":true = cold snowy day.
Order in a scene (user rule): narrator describes first, then movement, then dialogue; the engine does this if narrator lines come first. A narrator line must describe the scene it is in, never the next one. Calm movement: one action at a time unless needed.
Pashto: the user is from Bajaur (northern/Yusufzai speech); avoid southern or literary words; show the user the text before rendering.
Pashto must be simple, everyday words that children from any region understand.
Sound is automatic (sound.py): scene "mood": happy|sad|tense|intro|none, "rain", "snow". "overlay":"title"|"like" with "text" for the opening and ending.
Story shape (from the style the user studied): intro + subscribe, narrator carries the story and introduces speakers, short simple dialogue, clear lesson, like/subscribe; about 8 minutes. Never copy another channel's story or lines.
Voices: put "lines" (Pashto text) in the scenes of `stories/<name>.json`, commit and push; the "Make voices" workflow saves mp3s in voices/; wait, `git pull`, then render. Voice per character: characters/voices.json.
The "Make video" workflow (Gemini) still works if the user wants to use GitHub alone.
