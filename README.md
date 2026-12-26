# bird-cartoon
Give an idea or a script, get a bird cartoon video.

## Make a video
**Actions** -> **Make video** -> **Run workflow** -> type your idea -> run.
(Or leave the box empty and write in `story.txt`.) Download **video** from the finished run.

## What is inside
| Folder / file | What it holds |
|---|---|
| `characters/characters.json` | all 26 birds: name, role, size, colours |
| `characters/all.png`, `characters/previews/` | pictures of the birds |
| `actions/actions.json` | 12 actions |
| `backgrounds.py`, `places.py`, `assets/places/` | 17 places |
| `pictures.py`, `assets/packs/`, `assets/images/` | ready-made and your own picture backgrounds |
| `layout.py` | keeps birds from covering each other |
| `objects.py`, `assets/objects/` | objects |
| `camera.py` | camera moves |
| `planner.py` | Gemini: idea -> script -> scenes |
| `engine.py` | draws the video |

If a story needs a new place or object, Gemini describes it with simple shapes. It is saved in `assets/` and used again. These look simpler than the built-in ones.

No voice or sound yet.

## From chat
Tell Claude your idea. See CLAUDE.md.

## Pictures from Vecteezy
Add secrets VECTEEZY_ACCOUNT_ID and VECTEEZY_API_KEY, then list pictures in wanted.txt (see the top of that file).
