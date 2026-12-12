# Exercise solution

def clear_large_results(messages, max_chars):
    out = []
    for m in messages:
        if not _tool_results(m):
            out.append(m); continue
        blocks = [dict(b, content=f"[cleared: {len(b['content'])} characters]") if b.get('type') == 'tool_result' and isinstance(b.get('content'), str) and len(b['content']) > max_chars else b for b in m['content']]
        out.append({'role': m['role'], 'content': blocks})
    return out

Tests: build history(5, 2000) plus one short result; call clear_large_results(msgs, 1000); assert the long results contain "[cleared: 2009 characters]" ("order N: " plus 2000 x) and the short one is unchanged; assert the original list still holds the long text (compare with a deep copy taken before). When this solution was run on 2026-12-12 with both checks in one test function, the result was 8 passed (9 with two separate tests).
