# Test set

- **Origin:** AI-assisted synthetic. 100 messages drafted with Claude on 28 Nov 2026, starting from the
  4 example lines already in the draft. **Not hand-written.**
- **Human review: PENDING.** No person has checked the labels, wording or realism yet.
- **Independence:** drafted without reading the generated training rows. Training data comes from a different
  model (Qwen). The draft and the training categories share the same family descriptions and labelling rules,
  so the test set is not independent of the project design.
- **Groups:** scam_seen 30, scam_unseen 15, suspicious 15, safe_everyday 25, safe_hard 15.
- **Held out of training:** PTA impersonation, FBR refund impersonation, crypto/investment schemes.
- **Placeholders:** `[PHONE]`, `[LINK]`, `[OTP]`; helplines are `111-XXX-XXX`.
- **Never** used for training or validation. Check with `python src/check_leakage.py`.
- Files: `data/test_draft.txt` (source), `data/test_handwritten.jsonl` (built; the name is historical).
