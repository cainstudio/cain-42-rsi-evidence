# E427-N — Byzantine retrieval: union, not majority

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `BYZANTINE_INDEX_UNION_SUPPORTED`.** The index is the mechanism (E424-N); here the index lies. Three
replicas serve 16-record buckets; one or two may **omit** the correct record.

- one lying replica, trusted: **0%**
- majority membership, one liar: **100%**
- majority membership, two liars: **0%**
- **union of the three buckets, two liars: 100%**
- union examines **8.6** candidates; a full scan examines
  **105.6**

**The law:** for retrieval, *completeness* is a set-union property, not a vote. A majority restores
the missing record only while the honest replicas are a majority. A union restores it as long as
**one** replica is honest — two colluding replicas cannot remove what the third holds. Union does not
restore truth about which record is correct; it restores the candidate set, and the filter still
decides.
