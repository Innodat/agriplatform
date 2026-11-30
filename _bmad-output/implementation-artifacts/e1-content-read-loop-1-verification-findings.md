# CONTENT-READ loop1 verification findings — supplied by user

Both findings are pre-verified regression/qualification gaps, individually triaged in
the owning spec as L1-V1/L1-V2. Full review is now available; no layer is pending.

## L1-V1: persisted read attribution

owned_api.py forwards actor/account into Repository.observe, but retained tests do not
inspect those persisted fields. Removing the arguments defaults both to None while
byte responses and existing assertions pass. Extend actual HTTP/native SQL checks with
distinct executor/initiator identities and assert actor, account, configured executor and
operation UUID on persisted read observations. Reviewer disposition: patch.

## L1-V2: full capacity after native disconnect

large_proof closes concurrent sockets then proves only one HEAD succeeds. One leaked
permit in a16-stream batch still allows that request; capacity_recovered would be false
assurance. Reacquire all16global slots and both slots for the affected accounts, using
the same identities, before reporting full recovery. Reviewer disposition: patch.
