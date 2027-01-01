# Authenticated waiting-state compatibility

Hosted run 52876399722 and diagnostic artifact 18292918443 report waiting, queued, queued, in_progress, success in chronological order. Recognize waiting only as a historical nonterminal state; latest success remains mandatory. Five regression tests use observed lifecycle fields without fabricating historical association evidence. No change to archive recovery, pagination, association, diagnostic retention or publication authority. Public VERSION unchanged.
