## 3.3 Install development dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -e .
```

## 3.4 Run the application directly

```powershell
python -m sonx_music_hub.app
```
Alternatively:

```powershell
python sonx_music_hub/app.py
```

## 3.5 Run automated tests

Once automated tests are implemented, install pytest:

```powershell
python -m pip install pytest
```

Run:

```powershell
python -m pytest -v
```

Expected:

```text
================ test session starts ================
...
================ tests passed =======================
```

# 4. Phase 2 — Test the local terminal command
```powershell
python -m pip install -e .
```

## 4.2 Verify the command
```powershell
Get-Command sonx-music-hub
```

## 4.3 Launch the application
```powershell
sonx-music-hub
```

## 4.4 Verify the installed package
```powershell
python -m pip show sonx-music-hub
```
# 5. Phase 3 — Prepare the distribution package

## 5.1 Check package metadata
Open `pyproject.toml`.

Verify these important properties:
| Property | Expected |
|---|---|
| Project name | sonx-music-hub |
| Version | 0.1.0 |
| Python requirement | >=3.9 |
| README | README.md |
| License | MIT |
| Entry point | sonx_music_hub.app:main |
| UI dependency | Textual |

All runtime dependencies must be declared in `pyproject.toml`.

## 5.2 Update README

The README should include:
- Project introduction.
- Features currently implemented.
- Python requirements.
- Installation instructions.
- Launch command.
- Keyboard controls.
- Supported platforms.
- License.

## 5.3 Check the LICENSE file
Verify that the MIT License contains the actual copyright holder.

## 5.4 Install packaging tools
```powershell
python -m pip install --upgrade build twine setuptools wheel
```

## 5.5 Remove previous distribution files
Only remove generated build artifacts, not your source code.
```powershell
if (Test-Path dist) {
    Remove-Item dist -Recurse -Force
}

if (Test-Path build) {
    Remove-Item build -Recurse -Force
}
```

## 5.6 Build the package
```powershell
python -m build
```

Expected distribution files:
```text
dist/
    sonx_music_hub-0.1.0-py3-none-any.whl
    sonx_music_hub-0.1.0.tar.gz
```

## 5.7 Validate the distribution
```powershell
python -m twine check dist/*
```

Expected:
```text
Checking dist/...whl: PASSED
Checking dist/...tar.gz: PASSED
```

Both must pass.
Note: Twine checks distribution metadata and rendering. It does not prove that the application works on every platform.
---

# 6. Phase 4 — Test locally using the built wheel

Before uploading, test the actual wheel rather than only the editable source installation.

## 6.1 Uninstall the editable installation
```powershell
python -m pip uninstall sonx-music-hub
```

## 6.2 Install the built wheel
```powershell
python -m pip install .\dist\sonx_music_hub-0.1.0-py3-none-any.whl
```

## 6.3 Launch
```powershell
sonx-music-hub
```

## 6.4 Verify
```powershell
python -m pip show sonx-music-hub
```

Check that the installed version is correct.
**Phase 4 is complete when the wheel works independently of the editable source installation.**
---

# 7. Phase 5 — Publish to TestPyPI

TestPyPI is the testing registry for Python packages.

Website:
https://test.pypi.org/
It is separate from official PyPI.
## 7.1 Create a TestPyPI account
https://test.pypi.org/account/register/
## 7.2 Generate an API token

Open:
https://test.pypi.org/manage/account/#api-tokens
Create a token.
Suggested name:
```text
sonx-test-upload
```

For the initial upload, use an account-scoped token if the project does not already exist.
Keep the token private.
## 7.3 Upload the package
From your development laptop:
```powershell
python -m twine upload --repository testpypi dist/*
```

When prompted:

```text
Username: __token__
Password: <your TestPyPI API token>
```

The password will not appear while typing.
## 7.4 Verify the upload
Open:

https://test.pypi.org/project/sonx-music-hub/

Verify:
- Project name.
- Version number.
- README.
- Distribution files.

**Phase 5 is complete when the uploaded release appears on TestPyPI.**

---

# 8. Phase 6 — Install from TestPyPI on another Windows laptop
This phase verifies that users can install Sonx without having the source code or development environment.

## 8.1 Prepare the other laptop
Install:
- Python 3.9 or newer.
- pipx.
- UV if using the UV backend.

Verify:

```cmd
py --version
py -m pip --version
pipx --version
```

If pipx has an outdated shared pip environment, UV can be used as an alternative backend.
Install UV if required:
```cmd
py -m pip install --user uv
```

Verify:
```cmd
uv --version
```

If the command is not found, try:
```cmd
py -m uv --version
```

## 8.2 Install Sonx from TestPyPI

Use:
```cmd
pipx install sonx-music-hub --backend uv --index-url https://test.pypi.org/simple/ --pip-args="--extra-index-url https://pypi.org/simple/"
```

Explanation:

| Option | Purpose |
|---|---|
| `pipx install` | Installs the application in an isolated environment |
| `--backend uv` | Uses UV as the installation backend |
| `--index-url` | Gets Sonx from TestPyPI |
| `--extra-index-url` | Makes official PyPI available for dependencies |

Do not use `--no-deps` for the final dependency test.

All runtime dependencies must install automatically.

## 8.3 Verify installation

```cmd
pipx list
```

Expected:

```text
venvs are in ...
apps are exposed on your PATH
package sonx-music-hub ...
```

## 8.4 Launch Sonx
```cmd
sonx-music-hub
```

Expected:
- Welcome screen opens.
- UI renders correctly.
- Keyboard controls work.
- Pressing `q` closes the application.

## 8.5 Verify removal

```cmd
pipx uninstall sonx-music-hub
```

Then:
```cmd
pipx list
```

The package should no longer appear.
**Phase 6 is complete when installation, launch and uninstall all work on another computer.**
---

# 9. Phase 7 — Publish officially to PyPI

Official PyPI is the production registry.
Website:
https://pypi.org/
This is where anyone can install Sonx using the normal pipx command.
## 9.1 Final pre-release checks

Before publishing, verify:
- [ ] TestPyPI installation passed.
- [ ] Another laptop launched Sonx successfully.
- [ ] README is accurate.
- [ ] MIT License is complete.
- [ ] Version is correct.
- [ ] All runtime dependencies are declared.
- [ ] Distribution checks passed.
- [ ] Package name is available on official PyPI.

## 9.2 Create an official PyPI account
https://pypi.org/account/register/

## 9.3 Generate a PyPI API token

Open:
https://pypi.org/manage/account/#api-tokens

Create a token.
Suggested name:

```text
sonx-production-upload
```

For the first upload, an account-scoped token may be needed to create the project.

After the project exists, use a project-scoped token for future uploads.

## 9.4 Upload to official PyPI
On your development laptop, activate your virtual environment.

Run:
```powershell
python -m twine upload dist/*
```

When prompted:

```text
Username: __token__
Password: <your official PyPI API token>
```

Wait for the upload to complete.

## 9.5 Verify official publication

Open:

https://pypi.org/project/sonx-music-hub/

Check:
- Package name.
- Version.
- README.
- MIT license.
- Distribution files.

**Phase 7 is complete when the package is visible on official PyPI.**

---

# 10. Phase 8 — Install the official release on another laptop

This is the final end-user installation test.

On the other Windows laptop:
## 10.1 Verify pipx

```cmd
pipx --version
```

## 10.2 Install Sonx from official PyPI
```cmd
pipx install sonx-music-hub
```

This time, no TestPyPI options should be needed.
No manual Textual installation or `pipx inject` should be needed.

## 10.3 Launch the application

```cmd
sonx-music-hub
```

## 10.4 Verify the package
```cmd
pipx list
```

Verify that Sonx Music Hub is installed.

## 10.5 Verify the public package page
https://pypi.org/project/sonx-music-hub/
The package page should show the official release.
**Phase 8 is complete when a new user can install and launch Sonx using only the official PyPI package.**

---

# 11. macOS installation and testing
The package should also be tested on macOS.

## 11.1 Install Python
Use an appropriate Python installation, ensuring Python 3.9 or newer.

Verify:

```bash
python3 --version
```

## 11.2 Install pipx

One option with Homebrew:
```bash
brew install pipx
pipx ensurepath
```

Restart the terminal.
Verify:

```bash
pipx --version
```

## 11.3 Install the official release

```bash
pipx install sonx-music-hub
```

## 11.4 Launch
```bash
sonx-music-hub
```

Verify:
- Application opens.
- Textual UI renders correctly.
- Keyboard controls work.
- Application exits cleanly.

For the completed music player, also test MPV installation, playback, audio device access and process shutdown on macOS.

---
Before publishing a new version:

1. Update `version` in `pyproject.toml`.
2. Update the version in documentation where necessary.
3. Run automated tests.
4. Remove old `dist` and `build` directories.
5. Build again.
6. Run Twine validation.
7. Upload the new version to TestPyPI.
8. Test on another laptop.
9. Upload to official PyPI.
---
# 15. Final release workflow — Quick reference

For everyday development and releases, this is the command sequence to remember.

**1. Activate environment**

```powershell
.\venv\Scripts\Activate.ps1
```

**2. Install updated project**

```powershell
python -m pip install -e .
```

**3. Run application**

```powershell
sonx-music-hub
```

**4. Run tests**

```powershell
python -m pytest -v
```

**5. Clean old builds**

```powershell
Remove-Item dist, build -Recurse -Force -ErrorAction SilentlyContinue
```

**6. Build**

```powershell
python -m build
```

**7. Validate**

```powershell
python -m twine check dist/*
```

**8. Upload to TestPyPI**

```powershell
python -m twine upload --repository testpypi dist/*
```

**9. Install from TestPyPI on another laptop**

```cmd
pipx install sonx-music-hub --backend uv --index-url https://test.pypi.org/simple/ --pip-args="--extra-index-url https://pypi.org/simple/"
```

**10. Upload to official PyPI**

```powershell
python -m twine upload dist/*
```

**11. Install from official PyPI**

```cmd
pipx install sonx-music-hub
```

**12. Launch**

```cmd
sonx-music-hub
```
---