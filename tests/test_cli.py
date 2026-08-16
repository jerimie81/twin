from twin.cli.main import main


def test_cli_status(capsys):
    rc = main(["status"])
    assert rc == 0
    captured = capsys.readouterr()
    assert "Operating Mode" in captured.out
    assert "Provider" in captured.out
    assert "MODE:ACTIVE" in captured.out


def test_cli_review(capsys):
    rc = main(["review", "--action", "list"])
    assert rc == 0
    captured = capsys.readouterr()
    assert "Daily Review" in captured.out


def test_cli_generate_mock(capsys):
    rc = main(["generate", "Hello Twin", "--profile", "twin"])
    assert rc == 0
    captured = capsys.readouterr()
    assert "[mock] Received 10 chars: Hello Twin" in captured.out


def test_cli_generate_assistant_disclosure(capsys):
    rc = main(["generate", "Hello External", "--profile", "assistant"])
    assert rc == 0
    captured = capsys.readouterr()
    assert "[AI Disclosure]" in captured.out


def test_cli_draft_and_connectors(capsys):
    rc_draft = main(["draft", "list"])
    assert rc_draft == 0
    captured_draft = capsys.readouterr()
    assert "Drafting Engine" in captured_draft.out

    rc_conn = main(["connectors", "--action", "status"])
    assert rc_conn == 0
    captured_conn = capsys.readouterr()
    assert "Connector Registry" in captured_conn.out


def test_cli_proactive_and_safety(capsys):
    rc_pro = main(["proactive", "--action", "status"])
    assert rc_pro == 0
    captured_pro = capsys.readouterr()
    assert "Proactive Engine" in captured_pro.out

    # Simulated drill pass
    rc_safe = main(["safety", "--drill-facility", "Simulation Alpha"])
    assert rc_safe == 0
    captured_safe = capsys.readouterr()
    assert "PASSED" in captured_safe.out

    # Live network drill blocked
    rc_safe_live = main(["safety", "--live"])
    assert rc_safe_live == 1
    captured_live = capsys.readouterr()
    assert "BLOCKED" in captured_live.out
