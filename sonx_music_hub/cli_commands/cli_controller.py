from sonx_music_hub.version_controller import UpdateCheckResult, check_for_update, install_update

def check_updates_from_terminal() -> UpdateCheckResult:
    """Check for available updates from the terminal."""

    print("\nChecking for updates...\n")

    result = check_for_update()

    if result.error:
        print(f"Unable to check for updates: {result.error}")
        raise SystemExit(1)

    print(f"Installed version: {result.current_version}")
    print(f"Latest version:    {result.latest_version}")

    if result.update_available:
        print("\nAn update is available!")
    else:
        print("\nSonx Music Hub is already up to date.")

    return result


def upgrade_from_terminal() -> None:
    """Ask for confirmation and install an available update."""

    result = check_updates_from_terminal()

    if not result.update_available:
        return

    print("\nDo you want to upgrade Sonx Music Hub?")

    while True:
        try:
            answer = input("Continue? (y/n): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nUpgrade cancelled.")
            return

        if answer in ("y", "yes"):
            break

        if answer in ("n", "no"):
            print("\nUpgrade cancelled.")
            return

        print("Please enter y/yes or n/no.")

    print("\nStarting upgrade...\n")

    install_result = install_update(
        on_output=lambda line: print(line, flush=True)
    )

    if not install_result.success:
        print("\nUpgrade failed.")

        if install_result.error:
            print(install_result.error)

        raise SystemExit(1)

    print("\nUpdate completed successfully!")
    print("Please restart Sonx Music Hub to use the new version.")