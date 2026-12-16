"""Finite checks shared by experimental scheduled-capture diagnostics."""
def require_origin(source, observed):
    if type(source) is not int or source < 1 or source != observed:
        raise ValueError('source and maintained origin disagree')


def record_budget_fits(used, active_reserve=207, terminal_reserve=1):
    return (type(used) is int and 0 <= used and active_reserve >= 0 and
            terminal_reserve >= 1 and used + active_reserve + terminal_reserve <= 255)


def require_ack(target, acknowledgements):
    expected = (2, target, 0, 0, target)
    if expected not in acknowledgements:
        raise ValueError('request not acknowledged before input event')


def callback_record_reserve_fits(used):
    # The existing observer can emit V+R+P after a successful callback.
    return type(used) is int and 0 <= used <= 252


def certification_budget(active, targets, event_count, prefix_records):
    """Conservative static screen, not a prediction of actual record count.

    Independent contexts deliberately count overlaps twice. Failure means this
    certificate did not fit; it does NOT prove every reachable history overflows.
    PNG/host-delay tail is not bounded here and can only increase the obligation.
    """
    if (not 1 <= active <= 3600 or not targets or len(targets) > 6 or
            targets != sorted(set(targets)) or not 0 <= event_count <= 64 or
            any(type(f) is not int or not 1 <= f <= active for f in targets)):
        raise ValueError('invalid diagnostic schedule bounds')
    burst_start=max(0, targets[0]-40)
    base_burst=max(sum((f+phase)%32 == 0 or
                      (burst_start <= f <= targets[-1] and (f+phase)%2 == 0)
                      for f in range(active+1)) for phase in range(32))
    # Each changed input can emit S + transition V + context V at ages4/8.
    events=4*event_count
    # Source-origin neutral V and its ages4/8; final wait can reach next V.
    origin_context, horizon_tail, terminal=3,1,1
    total=prefix_records+base_burst+events+origin_context+horizon_tail+terminal
    return dict(base_burst=base_burst,events=events,origin_context=origin_context,
                horizon_tail=horizon_tail,terminal=terminal,prefix=prefix_records,
                total=total,fit=total<=255,additional_capture_delay_unbounded=True)


def conditional_budget(active, targets, events, prefix_records):
    """Certificate valid ONLY with checked edge/burst/window-close guards."""
    certification_budget(active,targets,len(events),prefix_records)
    end=targets[-1];start=max(0,targets[0]-40)
    union=max(sum((f+p)%32==0 or
                  (start<=f<=end and (f+p)%2==0) or f in (0,3,7)
                  for f in range(end+1)) for p in range(32))
    overlaps=[start<=f and f+32+7<=end for f,mask in events]
    # Transition V at edge/e+3/e+7 contains at least one even sequence.
    event_records=sum(3 if overlap else 4 for overlap in overlaps)
    total=prefix_records+union+event_records+1
    return dict(prefix=prefix_records,cadence_origin_union=union,event_records=event_records,
                overlap_events=sum(overlaps),terminal=1,total=total,fit=total<=255,
                edge_lag_limit=32,context_hold=7,close_after_last_callback=True,
                additional_capture_delay_records=0,overlap_flags=overlaps)
