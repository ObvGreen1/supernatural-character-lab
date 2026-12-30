# Supernatural Character Lab

Minecraft 26.3 Fabric tool for previewing your own Blockbench models.
An empty slot shows a grey mannequin.

## Build and run (Java 25)
- `gradlew.bat build` creates the JAR in `build\libs`. Install it with Fabric Loader and Fabric API.
- `gradlew.bat runClient` starts the development client. Cheats must be on to use the commands.

## Adding models
Put files in `<game folder>\config\supernatural_character_lab\models\CHR-001\` (through CHR-025).
In the development client the game folder is `run`.
- File names become variant names: lowercase letters, numbers and `_`, e.g. `default.bbmodel`.
- Cube elements only (no meshes). Textures must be embedded in the .bbmodel. No animations.
- Posing needs groups named `head`, `left_arm`, `right_arm` (legs are recognised but not posed).
- Models face north. 16 units = 1 block.

## Commands
| Command | Effect |
|---|---|
| `/spchar list` | Slots and variants |
| `/spchar spawn <id> [count 1-20 or variant]` | Spawn previews |
| `/spchar info <id>` | File, faces, textures, posable parts |
| `/spchar pose <id> idle\|tpose` | Pose spawned previews |
| `/spchar showcase` | Replace previews with one of each variant (max 100) |
| `/spchar remove` / `remove all` | Remove within 32 blocks / all loaded |
| `/spchar reload` | Re-read model files |

## Limits
- "Rig" means rotating named groups. There is no skeleton with elbows or knees.
- Per-character names and scale settings are not implemented.

## Testing
No automated tests are included.
