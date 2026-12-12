# Exercise solution

SENT = {}. def notify(state, config): tid = config['configurable']['thread_id']; SENT.setdefault(tid, f"Address of order {state['order_id']} changed."); return {'log': ['notify']}. In build(): g.add_node('notify', notify); replace the END edge of change with g.add_edge('change', 'notify') and g.add_edge('notify', END) (change is removed from the END loop).

Tests: reset graph.SENT in the fixture; approved run in thread t6: after resume assert list(graph.SENT) == ['t6']; refused run in t7: assert graph.SENT == {}. Update the expected log of the approval test to end with 'change', 'notify', and the retry test to expect 'notify' as the last log entry. Result when this solution was run on 2026-12-12: 7 passed.
