# FUTO Keyboard with Bopomofo (注音)

This is an unofficial, personal fork of [FUTO Keyboard](https://github.com/futo-org/android-keyboard)
that adds a Bopomofo (Zhuyin, 注音) keyboard:

- a 大千 (Da Qian) layout arranged like Gboard's Zhuyin keyboard, with two symbol pages
- typing through FUTO's built-in Rime engine, with a Traditional Chinese (Taiwan) Zhuyin dictionary
- long-press keys for symbols, and a space key that types the first tone

It is not made, endorsed or supported by FUTO. Please don't report problems with it
to FUTO; open an issue on this fork instead.

There are no ready-made downloads. You build the app and its dictionary yourself.
The steps below are tested on x86_64 Linux only.

## What you need

- x86_64 Linux with [Nix](https://nixos.org/download/) and flakes turned on
  (`experimental-features = nix-command flakes` in `~/.config/nix/nix.conf`).
  The dev shell brings everything else: JDK 17, the Android SDK and NDK, Python and zip.
  You don't need Android Studio.
- An Android phone, and a way to copy two files to it (USB, `adb`, or any file-sharing app).

## 1. Get the code

```
git clone --branch bopomofo --recurse-submodules https://github.com/appleboblin/android-keyboard.git
cd android-keyboard
git branch master origin/master
```

The last line is needed: the build numbers the app by counting the commits on a local
`master` branch, and stops with `versionCode is set to -1` without one.

## 2. Build the app

```
nix develop -c ./gradlew assembleUnstableRelease
```

The first run downloads the Android SDK, NDK and Gradle dependencies, so it takes a while.
The app is at `build/outputs/apk/unstable/release/android-keyboard-unstable-release.apk`.
Warnings about missing Git tags are normal.

## 3. Build the dictionary

```
nix develop -c bash bopomofo/dictionary/build.sh
```

The dictionary is at `build/bopomofo/zidian-bopomofo-mcb-20261209.dict`.

## 4. Install and set it up on the phone

1. **Copy both files to the phone,** for example into Downloads: the `.apk` and the `.dict`.
2. **Install the app.** Open the `.apk` in the phone's Files app and allow installing from it
   when Android asks. With USB debugging on, `adb install <the .apk>` works too.
3. **Turn the keyboard on.** Open the app, *FUTO Keyboard [Dev Build]*, and follow its setup:
   - *Open Input Method Settings*, turn on **FUTO Keyboard [Dev Build]**, and tap OK on
     Android's warning.
   - Back in the app, *Switch Input Methods* and pick **FUTO Keyboard [Dev Build]**.
4. **Add the Bopomofo layout.** In the app, open *Languages & Models* → *Add language*,
   search for "Chinese", pick **Chinese (Traditional Han)**, then **Chinese Bopomofo (Zhuyin)**.
5. **Import the dictionary.** Still in *Languages & Models*, scroll to the bottom, tap
   *Import resource file*, pick `zidian-bopomofo-mcb-20261209.dict`, and choose
   **中文 (繁體中文)**. The Chinese language's *Dictionary* line then shows
   *zidian-bopomofo-mcb-test (Imported)*.
6. **Start typing.** In any text field, long-press the space bar and pick
   **中文 (繁體中文)**. The first time, give it about 15 seconds before typing while it
   prepares the dictionary; keys typed during that time come out as plain letters. Type
   ㄋㄧˇ and 你 should appear in the suggestions.

Long-press the space bar again to switch back to English or another language.

## Good to know

- **It installs next to FUTO Keyboard, not over it.** This build is a separate app,
  `org.futo.inputmethod.latin.unstable`, so you can keep the official FUTO Keyboard
  installed for other languages.
- **It's signed with a public test key**, because this repo has no private signing key.
  Anyone could sign a different app with the same key, so only install builds you made
  yourself, and don't pass your APK around.
- **It doesn't update itself.** To update, pull this branch, build again and install the
  new APK over the old one. Ignore the app's update notice and *Check for updates manually*:
  they point to FUTO's own builds, not this fork.
- **Swipe typing is off,** and voice input wasn't tested.

## What changed from FUTO Keyboard

This fork modifies FUTO Keyboard. The changes, all on the `bopomofo` branch:

- `ChineseIME.kt`: the `bopomofo` layout hint selects the Taiwan Bopomofo Rime schema;
  the space key's first tone and the symbol pages work with it; a smaller suggestion row
  for Bopomofo only.
- `MoreKeySpec.java`: long-press keys can type a single literal character.
- `BaseKey.kt`, `KeyData.kt`, `Key.kt`, `LayoutEngine.kt`: an optional per-layout label size.
- `java/assets/layouts`: points at
  [appleboblin/futo-keyboard-layouts](https://github.com/appleboblin/futo-keyboard-layouts/tree/bopomofo),
  which adds the Bopomofo layout and symbol pages.
- `flake.nix`: a Nix dev shell for building.
- `bopomofo/`: the dictionary's sources and build script. This README replaces FUTO's.

## Where the dictionary comes from

`bopomofo/dictionary/build.sh` starts from FUTO's stock Chinese dictionary and adds a
Zhuyin word list. The sources are in `bopomofo/dictionary/source/`:

| File | What it is | From | License |
|---|---|---|---|
| `zhuyin_cedict.tsv` | Zhuyin readings with ranked words; the build turns it into `zhuyin_mcb.dict.yaml` | [Dynamic Zhuyin Keyboard](https://github.com/RaibowSky/dynamic-zhuyin-keyboard), built from [CC-CEDICT](https://cc-cedict.org/) and ranked with [McBopomofo](https://github.com/openvanilla/McBopomofo) data | Apache-2.0, CC BY-SA 4.0, MIT; see `DYNAMIC_ZHUYIN_LICENSE.txt` and `ZH_CEDICT_LICENSE.txt` |
| `bopomofo.schema.yaml`, `bopomofo_tw.schema.yaml` | Rime's Bopomofo schemas; the build points them at the word list above | [rime-bopomofo](https://github.com/rime/rime-bopomofo) | LGPL-3.0 |
| `zidian.dict` | FUTO's stock Chinese dictionary package | FUTO, bundling [rime-prelude](https://github.com/rime/rime-prelude), [rime-essay](https://github.com/rime/rime-essay), [rime-luna-pinyin](https://github.com/rime/rime-luna-pinyin), a stroke dictionary and [OpenCC](https://github.com/BYVoid/OpenCC) | LGPL-3.0 (Rime), Apache-2.0 (OpenCC); see the `LICENSE` files inside it |

Bopomofo typing uses the Zhuyin word list, the stroke dictionary (type `` ` `` to look a
character up by its strokes) and OpenCC's Taiwan conversion. The stock package's Pinyin
schemas stay in the dictionary but aren't used by this keyboard.

## License

FUTO Keyboard is licensed under the [FUTO Source First License 1.1](LICENSE.md), and so is
this fork. In short, you may use, build and share it free of charge for non-commercial
purposes, and must keep FUTO's notices; [LICENSE.md](LICENSE.md) has the actual terms.
The original AOSP keyboard code it's built on is Apache-2.0; see [NOTICE](NOTICE).
The layouts submodule is Apache-2.0, and the dictionary sources carry the licenses above.
