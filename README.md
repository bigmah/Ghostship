# Super Mario 64: The Forgotten Wing

Super Mario 64 as a native PC game, with a new wing in the castle: three hidden doors, five new courses, 35 more stars and new music. It's a fork of [Ghostship](https://github.com/HarbourMasters/Ghostship).

**You need your own copy of the game.** No ROM and none of the game's art or sound is in here. The build takes them from your ROM.

## Play it (macOS and Linux)

Paste this into a terminal:

```sh
curl -fsSL https://raw.githubusercontent.com/bigmah/Ghostship/main/install.sh | bash
```

It downloads the source to `~/Ghostship`, asks for your ROM, asks before installing what's missing, builds the game and starts it. The first time takes a few minutes.

- **Play again:** `~/Ghostship/play.sh`
- **Update:** run the same line again.
- **ROM:** Super Mario 64, US version. `.z64`, `.n64` and `.v64` all work.
- **macOS:** you need [Homebrew](https://brew.sh) and Apple's command line tools (`xcode-select --install`).
- **Linux:** Ubuntu, Debian, Fedora and Arch work as they are. For others, install the libraries in [docs/building.md](docs/building.md) first.
- **Windows:** there's no script yet. Follow [docs/building.md](docs/building.md#windows), but clone this repository instead of the one named there.
- **Another folder:** put `GHOSTSHIP_DIR=~/games/Ghostship` in front of `bash`.
- **Saves** are in `~/Ghostship/build-cmake/saves`. Copy them before you delete that folder.

<details>
<summary>Without the one-liner</summary>

It runs [install.sh](install.sh), which does this:

```sh
git clone --recurse-submodules https://github.com/bigmah/Ghostship.git
cd Ghostship
./play.sh path/to/your-rom.z64
```

</details>

### Where the new courses are

| Room | Where | Stars you need | Course |
|---|---|---|---|
| Nursery | Forgotten Wing: the new door in the lobby, left of the entrance | 0 | Toybox Tumble |
| Conservatory | Forgotten Wing | 5 | Windmill Hollow |
| Royal kitchen | Forgotten Wing | 10 | Sweet, Sweet Summit |
| Old cellar | Basement (behind Bowser's first key door) | 15 | Midnight Carnival |
| Observatory | Second floor (behind Bowser's second key door) | 35 | Starlight Orrery |

To look around without earning stars, press Esc and turn on **Dev Tools > General > Debug Mode**. It adds a level select to the main menu.

[Controls](#default-keyboard-configuration) are further down. To change the game yourself, see [PLAYBOOK.md](PLAYBOOK.md).

---

*The rest of this page is Ghostship's own README. Its downloads are the original Ghostship, without the new courses.*

# Ghostship

Lead Developers:
* [Lywx](https://www.github.com/kiritodv)

## Website & Discord

Official Website: https://www.harbourmasters.org/

If you're having any trouble after reading through this `README`, feel free ask for help in the Ghostship Support text channels. Please keep in mind that we do not condone piracy.

# Quick Start

Ghostship does not include any copyrighted assets.  You are required to provide a supported copy of the game.

### 1. Verify your ROM dump
The supported ROMs are US and JP versions. You can verify you have dumped a supported copy of the game by using the SHA-1 File Checksum Online at https://www.romhacking.net/hash/. 

* The SHA-1 hash for a US ROM is 9bef1128717f958171a4afac3ed78ee2bb4e86ce.
* The SHA-1 hash for a JP ROM is 8a20a5c83d6ceb0f0506cfc9fa20d8f438cafe51.

### 2. Verify your ROM is in .z64 format
Your ROM needs to be in .z64 format. If it's in .n64 format, use the following to convert it to a .z64: https://hack64.net/tools/swapper.php

### 2. Download Ghostship from [Releases](https://github.com/HarbourMasters/Ghostship/releases)

### 3. Generating the OTR from the ROM and Play!
#### Windows
* Extract every file from the zip into a folder of your choosing.
* Run Ghostship.exe and select your US or JP ROM.

#### Linux
* Extract every file from the zip into a folder of your choosing.
* Execute Ghostship.appimage. You may have to chmod +x the appimage via terminal.

#### MacOS
* Extract every file from the zip into a folder of your choosing.
* Run Ghostship and select your US or JP ROM.

#### Nintendo Switch
* Run one of the PC releases to generate an `sm64.o2r` file. After launching the game on PC, you will be able to find these files in the same directory as `Ghostship.exe` or `Ghostship.appimage`.
* Copy the files to your sd card

#### Android
* Install the APK and launch it.
* Tap **Choose Super Mario 64 ROM** and pick your own US or JP `.z64`. It is checked against the supported hashes, kept in the app's own storage, and converted into `sm64.o2r` on the device — no PC step, and no game data ships with the app.
* Extraction runs once and takes a few minutes; the game starts by itself when it finishes.
* Mods and saves are managed from the **Mods** button, which appears next to **Menu** while the in-game menu is open. Everything also lives on disk under `Android/data/dev.net64.ghostship/files/`, so mods can be dropped into `mods/` with a file manager instead.

#### Xbox (Developer Mode)
* Install `Ghostship.msix` on a console in Developer Mode with `tools\deploy-xbox.ps1` or the Device Portal's **Add** button (see [building instructions](docs/building.md#xbox-developer-mode)).
* The console has no file picker, so upload your `baserom.us.z64` (or an `sm64.o2r` made on PC) to the app's **LocalState** folder with the Device Portal's file explorer, then choose **Retry**. Saves, mods and logs live in the same folder.

# Configuration

### Default keyboard configuration
| N64 | A | B | Z | Start | Analog stick | C buttons | D-Pad |
| - | - | - | - | - | - | - | - |
| Keyboard | X | C | Z | Space | WASD | Arrow keys | TFGH |

### Other shortcuts
| Keys | Action |
| - | - |
| Esc | Toggle menu |
| Ctrl+R | Reset (inside levels) |
| F11 | Fullscreen |
| Tab | Toggle Alternate assets |

### Graphics Backends
Currently, there are four rendering APIs supported: DirectX 11 (Windows), OpenGL (all platforms), Metal (macOS), and Vulkan (only offered when your graphics driver supports it). You can change which API to use in the `Settings` menu of the menubar, which requires a restart. If you're having an issue with crashing, you can change the API in the `Ghostship.cfg.json` file by finding the `"Backend": {` block and changing the `Id` value; the game fills in the matching `Name` on the next launch. The IDs are `1` for `DirectX 11`, `2` for `OpenGL`, `3` for `Metal`, and `4` for `Vulkan`. `DirectX 11` is the default on Windows and `Metal` is the default on macOS.

# Custom Assets
Custom assets are packed in `.o2r` or `.otr` files. To use custom assets, place them in the `mods` folder.

If you're interested in creating and/or packing your own custom asset `.o2r`/`.otr` files, check out the following tools:
* [**retro - OTR and O2R generator**](https://github.com/HarbourMasters64/retro)
* [**fast64 - Blender plugin**](https://github.com/HarbourMasters/fast64)

# Development
### Building

If you want to manually compile Ghostship, please consult the [building instructions](https://github.com/HarbourMasters/Ghostship/blob/develop/docs/building.md).

### Playtesting
If you want to playtest a continuous integration build, you can find them at the links below. Keep in mind that these are for playtesting only, and you will likely encounter bugs and possibly crashes. 

* [Windows](https://nightly.link/HarbourMasters/Ghostship/workflows/main/develop/Ghostship-windows.zip)
* [macOS](https://nightly.link/HarbourMasters/Ghostship/workflows/main/develop/Ghostship-mac.zip)
* [Linux](https://nightly.link/HarbourMasters/Ghostship/workflows/main/develop/Ghostship-linux.zip)

<a href="https://github.com/Kenix3/libultraship/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/poweredbylus.darkmode.png">
    <img alt="Powered by libultraship" src="./docs/poweredbylus.lightmode.png">
  </picture>
</a>

# Special Thanks:

* [Kenix3](https://github.com/Kenix3) : for helping with the Engine development that were brought into other ports.
* [HM64 Team](https://github.com/harbourMasters) : for creating Libultraship and helping with various issues.
* [garrettjoecox](https://github.com/garrettjoecox) : for contributing with fixes to this port.
* [inspectredc](https://github.com/inspectredc) : for contributing to the extraction of the game's assets.
* [Malkierian](https://github.com/Malkierian) : for contributing to the extraction of the game's assets.
