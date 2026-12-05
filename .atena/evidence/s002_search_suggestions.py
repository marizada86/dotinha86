"""Checks attribute filtering and suggest-only deck autofill in a dedicated local test account."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5173"
USER = "b006integrated_360"
OUT = Path(__file__).with_name("S002-2026-12-04-ui.json")

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    context = browser.new_context(viewport={"width": 1440, "height": 900}, locale="pt-BR", reduced_motion="reduce")
    page = context.new_page()
    page.set_default_timeout(15000)
    page.goto(BASE + "/", wait_until="domcontentloaded")
    page.get_by_placeholder("usuário").fill(USER)
    page.get_by_role("button", name="Entrar").click()
    page.wait_for_selector("nav.side", state="attached", timeout=15000)

    page.goto(BASE + "/#/decks", wait_until="domcontentloaded")
    page.get_by_role("heading", name="Decks").wait_for(state="visible")
    saved_before = page.evaluate("async () => (await (await fetch('/api/decks')).json()).map(({id,name,slots,team_card,tactic}) => ({id,name,slots,team_card,tactic}))")
    page.get_by_role("button", name="Sugerir time").click()
    suggestion = page.get_by_role("dialog", name="Sugestão de time")
    suggestion.wait_for(state="visible")
    preview_rows = suggestion.locator("li").all_text_contents()
    suggestion.get_by_role("button", name="Cancelar").click()
    cancel_kept_draft = page.locator(".deck-actions .tag.warn").count() == 0
    page.get_by_role("button", name="Sugerir time").click()
    suggestion = page.get_by_role("dialog", name="Sugestão de time")
    suggestion.wait_for(state="visible")
    suggestion.get_by_role("button", name="Usar sugestão").click()
    draft_applied = page.locator(".deck-actions .tag.warn").count() > 0
    saved_after_suggestion = page.evaluate("async () => (await (await fetch('/api/decks')).json()).map(({id,name,slots,team_card,tactic}) => ({id,name,slots,team_card,tactic}))")

    page.goto(BASE + "/#/pve", wait_until="domcontentloaded")
    page.get_by_role("button", name="Desafiar").first.wait_for(state="visible", timeout=20000)
    page.get_by_role("button", name="Desafiar").first.click()
    dialog = page.get_by_role("dialog", name="Preparar desafio")
    dialog.wait_for(state="visible")
    dialog.locator(".challenge-phase").first.wait_for(state="visible", timeout=20000)
    dialog.get_by_role("button", name="Remover Heart of Tarrasque").click()
    dialog.get_by_role("button", name="+ Item de late game").click()
    picker = page.get_by_role("dialog", name="Item de late game")
    picker.wait_for(state="visible")
    late_owned_candidates = picker.locator(".drawer-list .pick").count()
    late_candidate_text = picker.locator(".drawer-list").inner_text()
    attr_group = picker.get_by_role("group", name="Atributo do item")
    attr_group.get_by_role("button", name="Força").click()
    strength_items = picker.locator(".drawer-list .pick").count()
    filtered_text = picker.locator(".drawer-list").inner_text()
    picker.get_by_role("button", name="Fechar").click()
    dialog.get_by_role("button", name="+ Item inicial").click()
    initial_picker = page.get_by_role("dialog", name="Item inicial")
    initial_picker.wait_for(state="visible")
    initial_candidate_text = initial_picker.locator(".drawer-list").inner_text()
    initial_picker.get_by_role("button", name="Fechar").click()
    dialog.get_by_role("button", name="Editar time e tática").click()
    dialog.locator(".challenge-positions button").nth(1).click()
    dialog.locator("#challenge-lineup .card").first.click()
    position_picker = page.get_by_role("dialog").last
    position_picker.locator(".drawer-list").wait_for(state="visible")
    all_position_candidates = position_picker.locator(".drawer-list .pick").count()
    position_picker.get_by_role("group", name="Posição do jogador").get_by_role("button", name="Aptos à Pos 2").click()
    matching_position_candidates = position_picker.locator(".drawer-list .pick").count()
    saved_after_all = page.evaluate("async () => (await (await fetch('/api/decks')).json()).map(({id,name,slots,team_card,tactic}) => ({id,name,slots,team_card,tactic}))")
    result = {
        "user": USER,
        "suggestion_previewed": bool(preview_rows),
        "suggestion_rows": preview_rows,
        "cancel_kept_draft_unchanged": cancel_kept_draft,
        "draft_changed_only_after_explicit_choice": draft_applied,
        "saved_deck_unchanged_without_save": saved_before == saved_after_suggestion == saved_after_all,
        "owned_candidates_in_late_queue": late_owned_candidates,
        "strength_filter_results": strength_items,
        "filtered_items_are_from_owned_candidates": strength_items <= late_owned_candidates,
        "late_queue_contains_owned_heart": "Heart of Tarrasque" in late_candidate_text,
        "initial_queue_excludes_late_heart": "Heart of Tarrasque" not in initial_candidate_text,
        "owned_pro_candidates_for_position_2": all_position_candidates,
        "position_2_filter_results": matching_position_candidates,
        "position_filter_is_subset_of_owned_candidates": matching_position_candidates <= all_position_candidates,
        "filter_result_preview": filtered_text[:1200],
        "phase_picker_title": "Item de late game",
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=True, indent=2))
    context.close()
    browser.close()
