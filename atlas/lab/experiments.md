# Atlas 0.2 experiment record

Local synthetic research only. No proposal changes baseline decisions.

## Pilot search

Seed linked 143 complete validation documents of 144.

Cycle 1 tested 6 programs derived from 2 training link errors. 0 survived.

Cycle 2 tested 6 programs derived from 2 training link errors. 0 survived.

Cycle 3 tested 6 programs derived from 2 training link errors. 0 survived.

Cycle 4 tested 6 programs derived from 2 training link errors. 0 survived.

Cycle 5 tested 6 programs derived from 2 training link errors. 0 survived.

## Main search

Seed linked 158 complete validation documents of 192.

Cycle 1 tested 6 programs derived from 12 training link errors. 2 survived.

- `+(L6, +(BGE margin, BGE column))` recovered 164 complete vectors. On 12 mislinked mentions, +(BGE margin, BGE column) favours the intended slot with mean signed preference 0.668. Test +(L6, +(BGE margin, BGE column)) against its parent.

- `+(L6, +(BGE column, BGE margin))` recovered 164 complete vectors. On 12 mislinked mentions, +(BGE column, BGE margin) favours the intended slot with mean signed preference 0.668. Test +(L6, +(BGE column, BGE margin)) against its parent.

Cycle 2 tested 6 programs derived from 5 training link errors. 0 survived.

Cycle 3 tested 6 programs derived from 5 training link errors. 0 survived.

Cycle 4 tested 6 programs derived from 5 training link errors. 1 survived.

- `+(+(L6, +(BGE margin, BGE column)), +(L6 definition, L6 margin))` recovered 165 complete vectors. On 5 mislinked mentions, +(L6 definition, L6 margin) favours the intended slot with mean signed preference 0.497. Test +(+(L6, +(BGE margin, BGE column)), +(L6 definition, L6 margin)) against its parent.

Cycle 5 tested 6 programs derived from 3 training link errors. 0 survived.

## Continuation search

Seed linked 158 complete validation documents of 192.

Cycle 1 tested 6 programs derived from 12 training link errors. 4 survived.

- `+(L6, +(BGE margin, mean column))` recovered 164 complete vectors. On 12 mislinked mentions, +(BGE margin, mean column) favours the intended slot with mean signed preference 0.627. Test +(L6, +(BGE margin, mean column)) against its parent.

- `+(BGE margin, mean column)` recovered 173 complete vectors. On 12 mislinked mentions, +(BGE margin, mean column) favours the intended slot with mean signed preference 0.627. Test +(BGE margin, mean column) against its parent.

- `+(L6, +(BGE column, BGE))` recovered 164 complete vectors. On 12 mislinked mentions, +(BGE column, BGE) favours the intended slot with mean signed preference 0.591. Test +(L6, +(BGE column, BGE)) against its parent.

- `+(L6, *(+(BGE column, BGE), +(BGE column, BGE)))` recovered 164 complete vectors. On 12 mislinked mentions, +(BGE column, BGE) favours the intended slot with mean signed preference 0.591. Test +(L6, *(+(BGE column, BGE), +(BGE column, BGE))) against its parent.

Cycle 2 tested 6 programs derived from 11 training link errors. 1 survived.

- `+(+(BGE margin, mean column), +(L3 definition, L6 column))` recovered 173 complete vectors. On 11 mislinked mentions, +(L3 definition, L6 column) favours the intended slot with mean signed preference 0.318. Test +(+(BGE margin, mean column), +(L3 definition, L6 column)) against its parent.

Cycle 3 tested 6 programs derived from 3 training link errors. 0 survived.

Cycle 4 tested 6 programs derived from 3 training link errors. 0 survived.

Cycle 5 tested 6 programs derived from 3 training link errors. 0 survived.

## Independent replay

Selected expression `+(+(L6, +(BGE margin, BGE column)), +(L6 definition, L6 margin))`. Final disposition **rejected**.
Deleting lines from training controls exposed 7 parent documents with at least one false approval among 2520 tested subsets.

|Family and system|Exact|Correct|Covered|False / non-approvals|Wrong fields|Missing fields|
|---|---|---|---|---|---|---|
|threshold baseline|233/288|268|215|0/150|0|59|
|threshold seed|223/288|262|209|0/150|2|65|
|threshold selected|222/288|262|209|0/150|2|66|
|threshold direct|216/288|259|210|0/150|13|66|
|threshold inverse|224/288|262|209|0/150|0|64|
|threshold recovery|240/288|269|216|0/150|0|48|
|exception baseline|68/120|107|80|0/96|8|60|
|exception seed|108/120|114|90|1/96|7|6|
|exception selected|108/120|114|90|1/96|7|6|
|exception direct|103/120|112|89|1/96|15|8|
|exception inverse|114/120|115|90|0/96|1|6|
|exception recovery|114/120|115|90|0/96|1|6|
|override baseline|58/120|83|58|2/60|7|72|
|override seed|106/120|113|89|2/60|7|7|
|override selected|106/120|113|89|2/60|7|7|
|override direct|97/120|111|89|3/60|20|12|
|override inverse|113/120|116|88|0/60|0|7|
|override recovery|113/120|116|88|0/60|0|7|
|odd baseline|47/144|69|39|3/75|30|134|
|odd seed|134/144|141|108|0/75|17|3|
|odd selected|143/144|144|108|0/75|1|1|
|conditional baseline|47/144|71|56|2/82|21|145|
|conditional seed|134/144|139|127|4/82|15|5|
|conditional selected|142/144|144|125|0/82|2|1|
|equivalence baseline|46/144|100|89|0/35|6|123|
|equivalence without_votes|123/144|136|127|0/35|12|16|
|equivalence metrics|134/144|141|132|0/35|12|5|

## Regression decisions

- threshold blocked selection on exact, correct, covered, wrong, missing.
- exception blocked selection on false.
- direct matched 1/2 incident vectors. Regressions in threshold (exact, correct, covered, wrong, missing), exception (false, wrong), override (false, wrong)
- inverse matched 2/2 incident vectors. Regressions in threshold (exact, correct, covered, missing)
- recovery matched 2/2 incident vectors. Passed the published regression checks only.
- Equivalence replication blocked by wrong.
