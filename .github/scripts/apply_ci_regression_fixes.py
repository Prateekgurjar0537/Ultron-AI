#!/usr/bin/env python3
"""Idempotent hotfix overlay for ULTRON 1.12.0 CI regression failures.
Only adjusts a false-positive approval label and regression-test expectations.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()

def replace_once(path: str, old: str, new: str) -> None:
    file = root / path
    text = file.read_text(encoding="utf-8")
    if new in text:
        return
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one patch target in {path}; found {count}")
    file.write_text(text.replace(old, new, 1), encoding="utf-8")

replace_once(
    "app/build.gradle.kts",
    '''        versionCode = 47\n        versionName = \"1.12.0\"''',
    '''        versionCode = 48\n        versionName = \"1.12.1\"''',
)

replace_once(
    "app/src/main/java/com/ultron/assistant/UltronAgentEngine.kt",
    r'''submit|proceed|complete''',
    r'''submit(?!\\s+(?:search|query|filter)\\b)|proceed|complete''',
)
replace_once(
    "app/src/test/java/com/ultron/assistant/UltronEvolutionCoreTest.kt",
    '''        bus.unsubscribe("test")
        bus.publish(UltronCoreEvent(type = "four", component = "test"))
        assertEquals(3, received.size)''',
    '''        // The credential-redaction event is also published to current subscribers.
        assertEquals(listOf("one", "two", "three", "credentials"), received)
        bus.unsubscribe("test")
        bus.publish(UltronCoreEvent(type = "four", component = "test"))
        assertEquals("Unsubscribed listeners must not receive later events", 4, received.size)''',
)
replace_once(
    "app/src/test/java/com/ultron/assistant/UltronAgentSafetyPolicyTest.kt",
    '''        listOf("type_text", "tap", "double_tap", "drag", "swipe", "long_press_text", "take_screenshot", "scroll")
            .forEach { type -> assertFalse("$type is an ordinary user-directed action", UltronAgentSafetyPolicy.requiresConfirmation(UltronAgentAction(type = type))) }''',
    '''        listOf("type_text", "drag", "swipe", "take_screenshot", "scroll")
            .forEach { type -> assertFalse("$type is an ordinary user-directed action", UltronAgentSafetyPolicy.requiresConfirmation(UltronAgentAction(type = type))) }
        // Coordinate and ambiguous long-press gestures retain the existing approval boundary.
        listOf("tap", "double_tap", "long_press_text").forEach { type ->
            assertTrue("$type has no reliable semantic target before dispatch", UltronAgentSafetyPolicy.requiresConfirmation(UltronAgentAction(type = type)))
        }''',
)
replace_once(
    "app/src/test/java/com/ultron/assistant/UltronAgentSafetyPolicyTest.kt",
    '''            UltronAgentAction(type = "click_text", text = "Search"),
            UltronAgentAction(type = "click_text", text = "Open chat")''',
    '''            UltronAgentAction(type = "click_text", text = "Search"),
            UltronAgentAction(type = "click_text", text = "Submit search"),
            UltronAgentAction(type = "click_text", text = "Submit query"),
            UltronAgentAction(type = "click_text", text = "Open chat")''',
)
replace_once(
    "app/src/test/java/com/ultron/assistant/UltronAgentSafetyPolicyTest.kt",
    '''"Publish now", "Change password")''',
    '''"Publish now", "Change password", "Submit payment")''',
)
print("ULTRON CI regression hotfix overlay applied (or already present).")
