def test_main_non_interactive_runs(capsys):
    """Smoke test to ensure `main` boots in CI-friendly mode."""
    import main

    # Run main in non-interactive mode and capture output
    main.main(["--non-interactive"])
    captured = capsys.readouterr()
    assert "platform_ok" in captured.out
