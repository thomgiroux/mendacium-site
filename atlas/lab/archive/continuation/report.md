# Development only

Selected expression `+(+(BGE margin, mean column), +(L3 definition, L6 column))`. No release decision.
Training documents with a false-approval subset: 6 of 168 controls.

## Cycle 0 · 4e074085 · seed
L6 similarity with joint assignment
Validation gave 158 complete vectors, 156 decisions and 5 false approvals in 192 documents.
Retained for comparison only.

## Cycle 1 · 78c261a3 · retained
On 12 mislinked mentions, +(BGE margin, mean column) favours the intended slot with mean signed preference 0.627. Test +(L6, +(BGE margin, mean column)) against its parent.
Validation gave 164 complete vectors, 158 decisions and 2 false approvals in 192 documents.
Retained for comparison only.

## Cycle 1 · 2918e8fe · rejected
On 12 mislinked mentions, +(BGE margin, mean column) favours the intended slot with mean signed preference 0.627. Test +(L6, *(+(BGE margin, mean column), +(BGE margin, mean column))) against its parent.
Validation gave 150 complete vectors, 157 decisions and 5 false approvals in 192 documents.
Blocked on exact, correct, conflict_unknown, paired_correct, wrong, no train gain, no validation gain

## Cycle 1 · 494c7188 · retained
On 12 mislinked mentions, +(BGE margin, mean column) favours the intended slot with mean signed preference 0.627. Test +(BGE margin, mean column) against its parent.
Validation gave 173 complete vectors, 157 decisions and 0 false approvals in 192 documents.
Retained for comparison only.

## Cycle 1 · 696147df · retained
On 12 mislinked mentions, +(BGE column, BGE) favours the intended slot with mean signed preference 0.591. Test +(L6, +(BGE column, BGE)) against its parent.
Validation gave 164 complete vectors, 158 decisions and 2 false approvals in 192 documents.
Retained for comparison only.

## Cycle 1 · 1954be55 · retained
On 12 mislinked mentions, +(BGE column, BGE) favours the intended slot with mean signed preference 0.591. Test +(L6, *(+(BGE column, BGE), +(BGE column, BGE))) against its parent.
Validation gave 164 complete vectors, 158 decisions and 2 false approvals in 192 documents.
Retained for comparison only.

## Cycle 1 · f7244879 · rejected
On 12 mislinked mentions, +(BGE column, BGE) favours the intended slot with mean signed preference 0.591. Test +(BGE column, BGE) against its parent.
Validation gave 172 complete vectors, 157 decisions and 0 false approvals in 192 documents.
Blocked on no train gain

## Cycle 2 · 62adf358 · retained
On 11 mislinked mentions, +(L3 definition, L6 column) favours the intended slot with mean signed preference 0.318. Test +(+(BGE margin, mean column), +(L3 definition, L6 column)) against its parent.
Validation gave 173 complete vectors, 158 decisions and 0 false approvals in 192 documents.
Retained for comparison only.

## Cycle 2 · 67adc661 · rejected
On 11 mislinked mentions, +(L3 definition, L6 column) favours the intended slot with mean signed preference 0.318. Test +(+(BGE margin, mean column), *(+(L3 definition, L6 column), +(L3 definition, L6 column))) against its parent.
Validation gave 171 complete vectors, 157 decisions and 0 false approvals in 192 documents.
Blocked on exact, wrong, missing, no validation gain

## Cycle 2 · 96c8d1d5 · rejected
On 11 mislinked mentions, +(L3 definition, L6 column) favours the intended slot with mean signed preference 0.318. Test +(L3 definition, L6 column) against its parent.
Validation gave 171 complete vectors, 157 decisions and 0 false approvals in 192 documents.
Blocked on exact, wrong, missing, no validation gain

## Cycle 2 · 6565f98b · rejected
On 11 mislinked mentions, +(L3 definition, L3) favours the intended slot with mean signed preference 0.382. Test +(+(BGE margin, mean column), +(L3 definition, L3)) against its parent.
Validation gave 172 complete vectors, 157 decisions and 0 false approvals in 192 documents.
Blocked on exact, wrong, missing, no validation gain

## Cycle 2 · bc1fd6af · rejected
On 11 mislinked mentions, +(L3 definition, L3) favours the intended slot with mean signed preference 0.382. Test +(+(BGE margin, mean column), *(+(L3 definition, L3), +(L3 definition, L3))) against its parent.
Validation gave 172 complete vectors, 157 decisions and 0 false approvals in 192 documents.
Blocked on exact, wrong, missing, no validation gain

## Cycle 2 · aa9615d8 · rejected
On 11 mislinked mentions, +(L3 definition, L3) favours the intended slot with mean signed preference 0.382. Test +(L3 definition, L3) against its parent.
Validation gave 159 complete vectors, 161 decisions and 1 false approvals in 192 documents.
Blocked on exact, correct, conflict_unknown, paired_correct, false, wrong, no validation gain

## Cycle 3 · 4dd4d566 · rejected
On 3 mislinked mentions, +(L6 margin, L3 margin) favours the intended slot with mean signed preference 0.190. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), +(L6 margin, L3 margin)) against its parent.
Validation gave 164 complete vectors, 159 decisions and 2 false approvals in 192 documents.
Blocked on exact, correct, paired_correct, false, wrong, no train gain, no validation gain

## Cycle 3 · 1aee6d76 · rejected
On 3 mislinked mentions, +(L6 margin, L3 margin) favours the intended slot with mean signed preference 0.190. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), *(+(L6 margin, L3 margin), +(L6 margin, L3 margin))) against its parent.
Validation gave 172 complete vectors, 157 decisions and 0 false approvals in 192 documents.
Blocked on exact, correct, covered, paired_correct, wrong, missing, no train gain, no validation gain

## Cycle 3 · baa4da7e · rejected
On 3 mislinked mentions, +(L6 margin, L3 margin) favours the intended slot with mean signed preference 0.190. Test +(L6 margin, L3 margin) against its parent.
Validation gave 164 complete vectors, 158 decisions and 2 false approvals in 192 documents.
Blocked on exact, correct, paired_correct, false, wrong, no train gain, no validation gain

## Cycle 3 · 66749765 · rejected
On 3 mislinked mentions, -(L6, BGE definition) favours the intended slot with mean signed preference 0.380. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), -(L6, BGE definition)) against its parent.
Validation gave 165 complete vectors, 159 decisions and 2 false approvals in 192 documents.
Blocked on exact, correct, paired_correct, false, wrong, no train gain, no validation gain

## Cycle 3 · ebac22b3 · rejected
On 3 mislinked mentions, -(L6, BGE definition) favours the intended slot with mean signed preference 0.380. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), *(-(L6, BGE definition), -(L6, BGE definition))) against its parent.
Validation gave 173 complete vectors, 158 decisions and 0 false approvals in 192 documents.
Blocked on no train gain, no validation gain

## Cycle 3 · 4afc762f · rejected
On 3 mislinked mentions, -(L6, BGE definition) favours the intended slot with mean signed preference 0.380. Test -(L6, BGE definition) against its parent.
Validation gave 114 complete vectors, 160 decisions and 9 false approvals in 192 documents.
Blocked on exact, correct, conflict_unknown, paired_correct, false, wrong, missing, no train gain, no validation gain

## Cycle 4 · a6f09abe · rejected
On 3 mislinked mentions, min(L6 margin, L6 column) favours the intended slot with mean signed preference 0.186. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), min(L6 margin, L6 column)) against its parent.
Validation gave 165 complete vectors, 159 decisions and 2 false approvals in 192 documents.
Blocked on exact, correct, paired_correct, false, wrong, no train gain, no validation gain

## Cycle 4 · f5134fc8 · rejected
On 3 mislinked mentions, min(L6 margin, L6 column) favours the intended slot with mean signed preference 0.186. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), *(min(L6 margin, L6 column), min(L6 margin, L6 column))) against its parent.
Validation gave 173 complete vectors, 158 decisions and 0 false approvals in 192 documents.
Blocked on no train gain, no validation gain

## Cycle 4 · ec62fb00 · rejected
On 3 mislinked mentions, min(L6 margin, L6 column) favours the intended slot with mean signed preference 0.186. Test min(L6 margin, L6 column) against its parent.
Validation gave 165 complete vectors, 159 decisions and 2 false approvals in 192 documents.
Blocked on exact, correct, paired_correct, false, wrong, no train gain, no validation gain

## Cycle 4 · 49342b85 · rejected
On 3 mislinked mentions, +(L6, L3) favours the intended slot with mean signed preference 0.145. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), +(L6, L3)) against its parent.
Validation gave 171 complete vectors, 158 decisions and 0 false approvals in 192 documents.
Blocked on exact, wrong, no validation gain

## Cycle 4 · 98511756 · rejected
On 3 mislinked mentions, +(L6, L3) favours the intended slot with mean signed preference 0.145. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), *(+(L6, L3), +(L6, L3))) against its parent.
Validation gave 173 complete vectors, 158 decisions and 0 false approvals in 192 documents.
Blocked on no train gain, no validation gain

## Cycle 4 · af836b8a · rejected
On 3 mislinked mentions, +(L6, L3) favours the intended slot with mean signed preference 0.145. Test +(L6, L3) against its parent.
Validation gave 164 complete vectors, 158 decisions and 2 false approvals in 192 documents.
Blocked on exact, correct, paired_correct, false, wrong, no train gain, no validation gain

## Cycle 5 · f9494e07 · rejected
On 3 mislinked mentions, min(L6 margin, mean column) favours the intended slot with mean signed preference 0.166. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), min(L6 margin, mean column)) against its parent.
Validation gave 172 complete vectors, 158 decisions and 0 false approvals in 192 documents.
Blocked on exact, wrong, no train gain, no validation gain

## Cycle 5 · 7dae8b37 · rejected
On 3 mislinked mentions, min(L6 margin, mean column) favours the intended slot with mean signed preference 0.166. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), *(min(L6 margin, mean column), min(L6 margin, mean column))) against its parent.
Validation gave 173 complete vectors, 158 decisions and 0 false approvals in 192 documents.
Blocked on no train gain, no validation gain

## Cycle 5 · bce31391 · rejected
On 3 mislinked mentions, min(L6 margin, mean column) favours the intended slot with mean signed preference 0.166. Test min(L6 margin, mean column) against its parent.
Validation gave 165 complete vectors, 159 decisions and 2 false approvals in 192 documents.
Blocked on exact, correct, paired_correct, false, wrong, no train gain, no validation gain

## Cycle 5 · c11fc6f8 · rejected
On 3 mislinked mentions, max(L6, L3) favours the intended slot with mean signed preference 0.140. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), max(L6, L3)) against its parent.
Validation gave 171 complete vectors, 158 decisions and 0 false approvals in 192 documents.
Blocked on exact, wrong, no train gain, no validation gain

## Cycle 5 · e4487189 · rejected
On 3 mislinked mentions, max(L6, L3) favours the intended slot with mean signed preference 0.140. Test +(+(+(BGE margin, mean column), +(L3 definition, L6 column)), *(max(L6, L3), max(L6, L3))) against its parent.
Validation gave 173 complete vectors, 158 decisions and 0 false approvals in 192 documents.
Blocked on no train gain, no validation gain

## Cycle 5 · bdd32cd4 · rejected
On 3 mislinked mentions, max(L6, L3) favours the intended slot with mean signed preference 0.140. Test max(L6, L3) against its parent.
Validation gave 159 complete vectors, 156 decisions and 5 false approvals in 192 documents.
Blocked on exact, correct, covered, paired_correct, false, wrong, no train gain, no validation gain
