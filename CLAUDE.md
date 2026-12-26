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
Use several actions at once ("fly+talk", "walk+peck"); blinking is automatic. The camera shows everyone while anything moves and goes only a little closer to a speaker (the user dislikes strong zoom that leaves others out); a line can set "look" to show the character it talks about.
Voices: put "lines" (Pashto text) in the scenes of `stories/<name>.json`, commit and push; the "Make voices" workflow saves mp3s in voices/; wait, `git pull`, then render. Voice per character: characters/voices.json.
The "Make video" workflow (Gemini) still works if the user wants to use GitHub alone.
