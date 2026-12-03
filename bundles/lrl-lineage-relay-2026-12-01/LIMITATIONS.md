# LRL-1 limitations

- constructed boolean functions on 8 inputs; the operator alphabets are declared by the operator
- the search is exact and bounded (depth <= 3); it is not open-ended program synthesis
- the relay is sequential over one shared record; concurrent lineages and conflicts are not tested
- the verifier is a separate code path in the same process, not an independent organisation
- one host; no external reviewer; no third-party audit
