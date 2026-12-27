# Windows Pointer Maker

[日本語](README.md) · [Pointer playground](https://natooo-studio.github.io/windows-pointer-maker/) · [Download the skill (ZIP)](https://github.com/natooo-studio/windows-pointer-maker/raw/refs/heads/main/windows-pointer-maker.zip)

![Windows Pointer Maker: 12 example custom mouse pointers featuring Kouseisha-chan](docs/pointer-maker-readme.webp)

A reusable ChatGPT/Codex skill that creates native Windows mouse pointers (cursors) from one reference character image. No separate resident desktop app is required to use the resulting files. Applying these files through system settings is supported only on Windows, not macOS.

- Choose any subset of 12 commonly useful Windows cursor roles.
- Choose a static CUR or looping animated ANI per role.
- Define precise hotspots and seven default sizes: 32/48/64/96/128/192/256 px in one file.
- Preview cursor movement, animation, position, light/dark backgrounds and enlarged details in an offline HTML page with an interactive mock design editor and a separate 12-role checklist. The initial playground uses native browser/OS cursors; a generated preview starts with the generated roles already loaded, while leaving all other roles native. Bulk-import matching role filenames (e.g. 通常選択.cur, ビジーです.ani; legacy English role IDs remain supported), or import local CUR and supported ANI files per role in the checklist; no network transfers or OS settings changes.
- Apply files using Windows mouse settings. Automatic application is optional, only for connected Windows sessions and with explicit approval.

## Quick start: give the GitHub URL to your AI
Share this repository URL and one reference character image with an AI that can retrieve GitHub files and run code. For example:

> Use the Windows Pointer Maker from this GitHub repository to create custom Windows pointers for my attached character.

No permanent skill installation is required for a one-off task. **For the assistant:** read [SKILL.md](windows-pointer-maker/SKILL.md), fetch the `windows-pointer-maker/` folder intact, follow the four sequential questions, then use [build_cursors.py](windows-pointer-maker/scripts/build_cursors.py) and its [preview template](windows-pointer-maker/assets/preview.html) as described in [convert.md](windows-pointer-maker/references/convert.md). For Markdown-only environments, use the verified [runtime recovery payload](windows-pointer-maker/references/runtime_files.md). Do not claim unavailable image-generation or code-execution capabilities. Changing Windows settings requires separate explicit permission.

## Install as a reusable skill
- ChatGPT: where Skills → Add → Upload from your computer is available, upload a ZIP containing the `windows-pointer-maker` skill folder ([official help](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), [OpenAI support ZIP guidance](https://community.openai.com/t/codex-created-a-skill-can-i-get-chatgpt-to-use-it/1408796/8)).
- Codex: extract the whole folder into the project's `.agents/skills/` or your user-level `~/.agents/skills/` ([official guide](https://developers.openai.com/codex/skills/)).

Invoke `windows-pointer-maker`, attach a character image, choose the cursor roles, choose static or animated formats, then choose an illustration style from suggestions or enter free text, and choose a single sprite sheet (recommended when feasible), individual image generation, or automatic selection. These are separate steps. Image generation availability depends on the client; existing transparent PNGs also work.

For conversion only, install Python 3.10+ and Pillow, then run:
```bash
python windows-pointer-maker/scripts/build_cursors.py config.json output
```

Deliver `cursor-pack.zip` only. Its `一括読み込み用` folder contains exactly one cursor file per chosen role, ready for bulk import; the preview, instructions and supporting material are organized separately.

See the [conversion reference](windows-pointer-maker/references/convert.md) for the JSON schema and [Windows instructions](windows-pointer-maker/references/windows.md) for testing and applying files.

## Apply in Windows
Extract the ZIP to a permanent folder. If available on Windows 11, open Settings → Accessibility → Mouse pointer and touch → Customize pointer images → Browse for the corresponding role. Use Reset to restore the standard cursor. Alternatively, open Settings → Bluetooth & devices → Mouse → Additional mouse settings → Pointers → select a role → Browse → Apply or OK. Keep the files in place. Multi-resolution ANI files may play correctly in the playground yet fail to load in Windows, as observed in a real Windows test; separate-size ANI variants loaded successfully. For multi-resolution animated cursors, choose exactly one size variant per animated cursor role under Windows設定用_ANI for Windows (for example, Windows設定用_ANI/64/ビジーです.ani for a 64px busy cursor; no need to assign all seven). Static CUR files contain multiple sizes in a single file; use that one file. Use the combined ANI files under 一括読み込み用 for the playground. New files still require Windows testing. The playground also contains these instructions.

The HTML preview is a simulation using the same pixel frames and hotspots, not evidence of file compatibility on Windows. The sample graphics are original programmatically generated shapes. The README includes only one approved flattened example image. No private or original reference illustrations, Windows settings, or credentials are included.

## License
[MIT License](LICENSE). Rights in reference characters and generated artwork are separate from the software license. The Kouseisha-chan example image shown in the README is not covered by the MIT license.
